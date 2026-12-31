# -*- coding: utf-8 -*-
"""规则一致性 lint：权重矩阵自洽、Schema 收紧、单一真相源、模式默认与旧措辞扫描。

用法：
  python scripts/lint_skill.py [--skill-dir <tiktok-product-review 目录>] [--json]
返回码：0=通过，1=存在错误。
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SKILL_DIR = HERE.parent
sys.path.insert(0, str(HERE))
from validate_report import SchemaChecker  # noqa: E402  同目录复用 Schema 校验器
ROLES = {"O", "A", "T", "D", "U1", "U2", "U3"}
LEGACY_RULE_PHRASES = ["竞品链接仅做内部诊断与避坑", "仅做内部诊断与避坑", "竞品只出避坑"]
LEGACY_DOC_PATTERNS = [r"M1\*\*（默认）", r"M1（默认）", r"M1 上架前预评审（默认）", r"M1\s*\(默认\)"]
REQUIRED_SCRIPTS = ["validate_report.py", "score_calc.py", "lint_skill.py"]
REQUIRED_SKILL_POINTERS = ["唯一真相源", "skill.json", "scripts/validate_report.py", "scripts/score_calc.py"]


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="tiktok-product-review 规则一致性 lint")
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.skill_dir)
    errors, checks = [], []

    def ok(name, cond, detail=""):
        checks.append({"check": name, "pass": bool(cond), "detail": detail})
        if not cond:
            errors.append(f"{name}: {detail}")

    # --- skill.json 存在与基础结构 ---
    sj_path = root / "skill.json"
    ok("skill.json 存在", sj_path.exists(), str(sj_path))
    if not sj_path.exists():
        print("缺少 skill.json，终止")
        sys.exit(1)
    sj = json.loads(sj_path.read_text(encoding="utf-8"))
    sc = sj.get("scoring_config", {})

    # --- 权重自洽 ---
    bw = {k: v["weight"] for k, v in sc.get("board_weights", {}).items()}
    ok("板块权重合计=100", sum(bw.values()) == 100, f"sum={sum(bw.values())}, weights={bw}")
    ok("板块数为 9", len(bw) == 9, str(len(bw)))
    rows = sc.get("board_role_weights", {})
    row_bad = []
    for b, v in rows.items():
        w = v.get("weights", {})
        if set(w.keys()) != ROLES or sum(w.values()) != 100 or v.get("owner") not in ROLES:
            row_bad.append(f"{b}: owner={v.get('owner')} roles={sorted(w)} sum={sum(w.values())}")
    ok("9 个板块内权重行自洽（7 角色/合计100/owner合法）", not row_bad and set(rows.keys()) == set(bw.keys()), "; ".join(row_bad))

    # --- priority_rules ---
    pr = sc.get("priority_rules", {})
    rule_ids = []
    for tier in ("P0", "P1", "P2"):
        spec = pr.get(tier, {})
        for r in spec.get("rule_ids", []):
            rule_ids.append(r.get("id"))
            if not str(r.get("id", "")).startswith(tier + "-"):
                errors.append(f"priority_rules.{tier}: rule_id={r.get('id')} 前缀不符")
    ok("priority_rules 规则号唯一且非空", len(rule_ids) == len(set(rule_ids)) and all(rule_ids), f"{len(rule_ids)} 条")
    ok("P0 五类规则齐全", len(pr.get("P0", {}).get("rule_ids", [])) == 5, str(len(pr.get("P0", {}).get("rule_ids", []))))

    # --- output_schema 收紧检查 ---
    os_ = sj.get("output_schema", {})
    props = set(os_.get("properties", {}).keys())
    req = set(os_.get("required", []))
    ok("output_schema 有顶层 required 且覆盖全部字段", bool(req) and req == props, f"required={len(req)} props={len(props)}")
    ok("output_schema 顶层 additionalProperties=false", os_.get("additionalProperties") is False, str(os_.get("additionalProperties")))
    hes = os_.get("properties", {}).get("hard_error_summary", {})
    ok("hard_error_summary 有 required 且闭合", bool(hes.get("required")) and hes.get("additionalProperties") is False, "")
    ai = sj.get("definitions", {}).get("actionItem", {})
    ok("actionItem 闭合且有 required", bool(ai.get("required")) and ai.get("additionalProperties") is False, "")
    pb = ai.get("properties", {}).get("priority_basis", {})
    ok("priority_basis 五字段必填且闭合", set(pb.get("required", [])) == {"rule_id", "rule_name", "hard_error", "evidence_verified", "matched_evidence_refs"} and pb.get("additionalProperties") is False, str(pb.get("required")))
    cp = os_.get("properties", {}).get("confirmation_package", {})
    ok("confirmation_package 有 required 且闭合", bool(cp.get("required")) and cp.get("additionalProperties") is False, "")

    # --- 模式默认统一 ---
    rc = sj.get("runtime_config", {})
    ok("runtime_config.default_mode=M2", rc.get("default_mode") == "M2", str(rc.get("default_mode")))
    ok("runtime_config.mode_resolution 已声明", bool(rc.get("mode_resolution")), "")

    # --- 文档与指针 ---
    sk = (root / "SKILL.md").read_text(encoding="utf-8") if (root / "SKILL.md").exists() else ""
    pm = (root / "prompt.md").read_text(encoding="utf-8") if (root / "prompt.md").exists() else ""
    rd = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").exists() else ""
    for ptr in REQUIRED_SKILL_POINTERS:
        ok(f"SKILL.md 含指针/脚本引用 {ptr}", ptr in sk, "缺失")
    ok("SKILL.md 未硬编码 M1 默认", not any(re.search(p, sk) for p in LEGACY_DOC_PATTERNS), "发现「M1（默认）」类表述")
    ok("prompt.md 未硬编码 M1 默认", not any(re.search(p, pm) for p in LEGACY_DOC_PATTERNS), "发现「M1（默认）」类表述")
    ok("prompt.md 含模式判定顺序", "模式判定顺序" in pm, "缺失")
    ok("SKILL.md 含模式判定顺序", "模式判定顺序" in sk or "模式判定" in sk, "缺失")
    ok("README.md 声明 skill.json 为数值唯一真相源", "唯一真相源" in rd, "缺失")
    ok("SKILL.md 不再重复 9×7 权重表", "| 板块 | R | O | A | T | D | U1 | U2 | U3 |" not in sk and "16 / 10 / 14 / 10 / 12 / 9 / 11 / 10 / 8" not in sk, "仍存在重复权重表/权重串")
    ok("prompt.md 引用校验脚本", "validate_report.py" in pm, "缺失")
    ok("SKILL.md 文件索引含 scripts 校验脚本", "scripts/validate_report.py" in sk and "scripts/score_calc.py" in sk, "缺失")

    # --- 脚本存在 ---
    for s in REQUIRED_SCRIPTS:
        ok(f"scripts/{s} 存在", (root / "scripts" / s).exists(), "")

    # --- rules/ 旧措辞扫描 ---
    for f in sorted((root / "rules").rglob("*")) if (root / "rules").exists() else []:
        if f.is_file():
            txt = f.read_text(encoding="utf-8", errors="ignore")
            for phrase in LEGACY_RULE_PHRASES:
                ok(f"rules/{f.name} 不含旧措辞「{phrase}」", phrase not in txt, "")
    us = root / "rules" / "sites" / "us.json"
    if us.exists():
        txt = us.read_text(encoding="utf-8")
        ok("us.json 归属规则与统一口径一致", "不影响评审范围、评分、建议与决策包" in txt and "仅做内部诊断与避坑" not in txt, "")

    # --- 模板与 Schema 对齐（忽略以下划线开头的注释键） ---
    def strip_private(obj):
        if isinstance(obj, dict):
            return {k: strip_private(v) for k, v in obj.items() if not str(k).startswith("_")}
        if isinstance(obj, list):
            return [strip_private(v) for v in obj]
        return obj

    chk = SchemaChecker(sj)
    at_path = root / "templates" / "action_item.template.json"
    if at_path.exists():
        at = json.loads(at_path.read_text(encoding="utf-8"))
        chk.errors.clear()
        chk.check(strip_private(at), {"$ref": "#/definitions/actionItem"}, "$(action_template)")
        ok("action_item 模板对齐 actionItem Schema（忽略 _template 注释键）", not chk.errors, "; ".join(chk.errors[:4]))
    else:
        ok("action_item.template.json 存在", False, "")
    cp_path = root / "templates" / "confirmation_package.template.json"
    if cp_path.exists():
        cpt = json.loads(cp_path.read_text(encoding="utf-8"))
        chk.errors.clear()
        chk.check(strip_private(cpt), sj.get("output_schema", {}).get("properties", {}).get("confirmation_package", {}), "$(confirmation_template)")
        ok("confirmation_package 模板对齐 confirmation_package Schema（忽略 _ 注释键）", not chk.errors, "; ".join(chk.errors[:4]))
        rv = (cpt.get("default_selection_policy") or {}).get("rules_version")
        ok("confirmation 模板 rules_version=当前 skill 版本", rv == sj.get("version"), f"rules_version={rv!r}, version={sj.get('version')!r}")
    else:
        ok("confirmation_package.template.json 存在", False, "")

    # --- 历史样例标记 ---
    for name in ("case_01_pass.md", "case_02_warn.md", "case_03_reject.md"):
        p = root / "examples" / name
        head = p.read_text(encoding="utf-8")[:1200] if p.exists() else ""
        ok(f"{name} 已标记 v0.3 历史样例", ("历史样例" in head and "v0.3" in head and "禁止作为当前输出格式模仿" in head), "缺少显著历史声明")
    for name in ("warn_case_expected.json", "reject_case_expected.json"):
        p = root / "test_cases" / name
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            note = data.get("_legacy_note") if isinstance(data, dict) else None
            ok(f"{name} 已标记 _legacy_note", isinstance(note, str) and "v0.3" in note, "缺少 v0.3 历史说明")
    c4_path = root / "examples" / "case_04_m2_yeoreo.md"
    c4 = c4_path.read_text(encoding="utf-8") if c4_path.exists() else ""
    ok("case_04 已按 v0.5.3 口径标注", "V0.5.3" in c4[:1600], "缺少 V0.5.3 口径说明")

    # --- 元数据同步 ---
    ok("skill.json update_time=2026-12-31", str(sj.get("update_time", "")).startswith("2026-12-31"), str(sj.get("update_time")))
    ok("skill.json 已记录 engineering_revision", bool(sj.get("engineering_revision")), "")
    ctype = sj.get("definitions", {}).get("actionItem", {}).get("properties", {}).get("confirmation", {}).get("type")
    ok("actionItem.confirmation 允许 null", isinstance(ctype, list) and "null" in ctype and "object" in ctype, str(ctype))
    ok("README 备份说明含不分发提示", "不随本 Skill 安装包分发" in rd, "缺少分发警示")

    # --- 内嵌 M2 取证 vendor 完整性 ---
    cap_dir = root / "scripts" / "capture"
    vendor_path = cap_dir / "VENDOR.json"
    expected_cap = {"collector.py", "pipeline.py", "download_images.py", "build_skill_input.py",
                    "field_audit.py", "make_ocr_sheets.py", "make_summary.py"}
    ok("scripts/capture/VENDOR.json 存在", vendor_path.exists(), "")
    if vendor_path.exists():
        vendor = json.loads(vendor_path.read_text(encoding="utf-8"))
        vfiles = vendor.get("files", {})
        ok("VENDOR.json 清单覆盖 7 个取证脚本", expected_cap <= set(vfiles.keys()), f"缺 {sorted(expected_cap - set(vfiles))}")
        mismatch = []
        for name, meta in vfiles.items():
            fp = cap_dir / name
            if not fp.exists():
                mismatch.append(f"{name} 缺失")
                continue
            if hashlib.sha256(fp.read_bytes()).hexdigest() != meta.get("sha256"):
                mismatch.append(f"{name} 哈希不符")
        ok("vendor 脚本与 VENDOR.json 哈希一致", not mismatch, "; ".join(mismatch))
        for name in sorted(expected_cap):
            ok(f"scripts/capture/{name} 存在", (cap_dir / name).exists(), "")
        up_dir = root.parent / "tiktok-listing-capture" / "scripts"
        if up_dir.exists():
            drift = []
            for name in sorted(expected_cap):
                u, l = up_dir / name, cap_dir / name
                if not u.exists():
                    continue
                if not l.exists() or hashlib.sha256(u.read_bytes()).hexdigest() != hashlib.sha256(l.read_bytes()).hexdigest():
                    drift.append(name)
            ok("vendor 与上游 tiktok-listing-capture/scripts 无漂移", not drift,
               f"漂移文件: {drift}；请同步 scripts/capture 并更新 VENDOR.json")
    ok("scripts/validate_input.py 存在", (root / "scripts" / "validate_input.py").exists(), "")
    for ref in ("references/m2_capture_workflow.md", "references/capture_data_contract.md"):
        ok(f"{ref} 存在", (root / ref).exists(), "")
    ok("SKILL.md 含 M2 取证入口与 validate_input", "M2 取证入口" in sk and "scripts/validate_input.py" in sk and "scripts/capture/pipeline.py" in sk, "")
    ok("prompt.md 含内嵌取证与 validate_input", "scripts/capture" in pm and "validate_input.py" in pm and "只读两阶段" in pm, "")
    ok("README.md 含 vendor 说明", "VENDOR.json" in rd and "scripts/capture" in rd, "")
    ok("SKILL.md 不再声明完全不抓取", "不调用平台接口、不抓取" not in sk, "仍有旧边界声明")
    ec = sj.get("runtime_config", {}).get("embedded_capture", {})
    ok("runtime_config.embedded_capture 已启用且只读", ec.get("enabled") is True and ec.get("vendor_of") == "tiktok-listing-capture" and ec.get("read_only") is True, str(ec)[:140])
    ok("input_schema.review_mode.default=M2", sj.get("input_schema", {}).get("properties", {}).get("review_mode", {}).get("default") == "M2", "")
    ok("engineering_revision 顶层与 runtime_config 一致", bool(sj.get("engineering_revision")) and sj.get("engineering_revision") == sj.get("runtime_config", {}).get("engineering_revision"), f'{sj.get("engineering_revision")!r} vs {sj.get("runtime_config", {}).get("engineering_revision")!r}')
    tc_readme = (root / "test_cases" / "README.md").read_text(encoding="utf-8") if (root / "test_cases" / "README.md").exists() else ""
    ok("test_cases/README 记录工程加固校验命令", all(x in tc_readme for x in ("validate_input.py", "validate_report.py", "VENDOR.json")))
    ok("scripts/run_regression.py 存在", (root / "scripts" / "run_regression.py").exists(), "")
    ok("回归夹具 valid_skill_input.json/valid_report.json 存在", (root / "test_cases" / "fixtures" / "valid_skill_input.json").exists() and (root / "test_cases" / "fixtures" / "valid_report.json").exists(), "")
    ok("test_cases/README 记录 run_regression.py", "run_regression.py" in tc_readme, "")
    cap_sk = (root.parent / "tiktok-listing-capture" / "SKILL.md").read_text(encoding="utf-8") if (root.parent / "tiktok-listing-capture" / "SKILL.md").exists() else ""
    if cap_sk:
        ok("capture SKILL 写明取证完整性规则 R-CAP-01/02", all(x in cap_sk for x in ("R-CAP-01", "R-CAP-02", "full_page.jpg", "重试 4 次")), "缺少规则章节")
    wf = (root / "references" / "m2_capture_workflow.md").read_text(encoding="utf-8") if (root / "references" / "m2_capture_workflow.md").exists() else ""
    ok("评审核查流程含 R-CAP-01/02 验收标准", all(x in wf for x in ("取证完整性验收标准", "R-CAP-01", "R-CAP-02", "--strict")), "缺少验收标准")
    vi = (root / "scripts" / "validate_input.py").read_text(encoding="utf-8") if (root / "scripts" / "validate_input.py").exists() else ""
    ok("validate_input 实现 R-CAP 检查与 --strict", all(x in vi for x in ("R-CAP-01", "R-CAP-02", "full_page.jpg", "--strict")), "缺少实现")
    ok("README 记录取证完整性规则与 --strict", "R-CAP-01" in rd and "--strict" in rd, "缺少说明")
    guide_path = root / "references" / "review_rules_guide.md"
    ok("references/review_rules_guide.md 存在", guide_path.exists(), "")
    if guide_path.exists():
        gd = guide_path.read_text(encoding="utf-8")
        ok("review_rules_guide 覆盖关键新规则", all(x in gd for x in ("R-CAP-01", "R-CAP-02", "--strict", "validate_report.py", "默认 M2", "验收清单", "execution_contract")), "缺少关键规则条款")
    ok("SKILL.md 引用 review_rules_guide", "review_rules_guide.md" in sk, "")
    ok("README.md 引用 review_rules_guide", "review_rules_guide.md" in rd, "")

    # --- JSON 文件可解析 ---
    for f in sorted(root.rglob("*.json")):
        if any(part in {"reviews", ".git"} for part in f.parts):
            continue
        try:
            json.loads(f.read_text(encoding="utf-8"))
        except Exception as exc:
            ok(f"JSON 可解析 {f.relative_to(root)}", False, str(exc))

    result = {"ok": not errors, "errors": errors, "checks": checks}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        failed = [c for c in checks if not c["pass"]]
        print(f"lint: {'PASS' if not errors else 'FAIL'} | checks={len(checks)} failed={len(failed)}")
        for c in failed:
            print("  [FAIL]", c["check"], c["detail"])
        if not failed:
            for c in checks:
                print("  [ok]", c["check"])
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
