# -*- coding: utf-8 -*-
"""tiktok-product-review 自动化回归 runner。

覆盖：规则 lint、脚本语法、内嵌取证 vendor 完整性（经 lint）、输入校验正/负例、
报告 Schema 与业务一致性正/负例、分数复算正/负例。全部使用自包含夹具，不依赖网络/浏览器/昨日证据。

用法：
  python scripts/run_regression.py [--json] [--report <results.json>]
返回码：0=全部通过，1=任一失败。
"""
import argparse
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY = sys.executable


def run_script(rel_or_abs, *args):
    p = subprocess.run([PY, str(rel_or_abs), *map(str, args)], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout, p.stderr


def run_json(rel_or_abs, *args):
    rc, out, err = run_script(rel_or_abs, *args)
    try:
        data = json.loads(out)
    except Exception:
        data = {"_raw": out[-800:], "_stderr": err[-800:]}
    return rc, data, out, err


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="tiktok-product-review 自动化回归")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--report", default=None, help="可选：把结果 JSON 写入文件")
    a = ap.parse_args()

    results = []

    def rec(name, ok, detail=""):
        results.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})

    fixtures = ROOT / "test_cases" / "fixtures"
    valid_in = json.loads((fixtures / "valid_skill_input.json").read_text(encoding="utf-8"))
    valid_report = json.loads((fixtures / "valid_report.json").read_text(encoding="utf-8"))

    # 1) lint（含 schema 收紧、模板对齐、legacy 标记、vendor 哈希/上游漂移）
    rc, data, out, err = run_json(HERE / "lint_skill.py", "--json")
    rec(f"lint_skill.py 全过（{len(data.get('checks', [])) if isinstance(data, dict) else 0} 项）", rc == 0 and isinstance(data, dict) and data.get("ok") is True,
        f"rc={rc} checks={len(data.get('checks', [])) if isinstance(data, dict) else '?'} failed={len(data.get('errors', [])) if isinstance(data, dict) else '?'}")

    # 2) py_compile 全部脚本
    py_files = [str(p) for p in sorted((ROOT / "scripts").rglob("*.py"))]
    p = subprocess.run([PY, "-m", "py_compile", *py_files], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rec("全部 scripts/**/*.py 可编译", p.returncode == 0, p.stderr[-300:] if p.returncode else f"{len(py_files)} 个文件")

    with tempfile.TemporaryDirectory(prefix="tpr_reg_") as td:
        T = Path(td)

        # 3) 输入校验：valid fixture
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--json")
        rec("validate_input 正例（无 evidence-dir）",
            rc == 0 and data.get("ok") is True and not data.get("errors") and not data.get("warnings"),
            f"rc={rc} warnings={len(data.get('warnings', []))}")

        # 构造最小证据目录
        ev = T / "evidence"
        (ev / "scripts").mkdir(parents=True)
        (ev / "images").mkdir(parents=True)
        (ev / "shots").mkdir(parents=True)
        (ev / "shots" / "S01.jpg").write_bytes(b"fake-s01")
        (ev / "shots" / "full_page.jpg").write_bytes(b"fake-full")
        (ev / "dom.html").write_text("<html></html>", encoding="utf-8")
        (ev / "scripts" / "embedded___MODERN_ROUTER_DATA__.json").write_text("{}", encoding="utf-8")
        (ev / "images" / "index.json").write_text("[]", encoding="utf-8")

        def write_manifest(**over):
            m = {"url": valid_in["url"], "site_code": "US", "review_mode": "M2", "challenge_page": False,
                 "screenshots": ["S01.jpg", "full_page.jpg"]}
            m.update(over)
            (ev / "manifest.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")

        write_manifest()
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--evidence-dir", ev, "--json")
        rec("validate_input 正例（含 evidence-dir）", rc == 0 and data.get("ok") is True, f"rc={rc} warnings={len(data.get('warnings', []))}")

        # 负例：challenge_page=true
        write_manifest(challenge_page=True)
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--evidence-dir", ev, "--json")
        rec("validate_input 拦截 PoW 挑战页", rc == 1 and any("challenge_page" in e for e in data.get("errors", [])),
            str(data.get("errors", [])[:1]))
        write_manifest()

        # 负例：模式与 manifest 不一致
        bad_mode = copy.deepcopy(valid_in); bad_mode["review_mode"] = "M1"
        bm = T / "bad_mode.json"; bm.write_text(json.dumps(bad_mode, ensure_ascii=False), encoding="utf-8")
        rc, data, out, err = run_json(HERE / "validate_input.py", bm, "--evidence-dir", ev, "--json")
        rec("validate_input 拦截 review_mode 与 manifest 不一致", rc == 1 and any("review_mode 与 manifest 不一致" in e for e in data.get("errors", [])),
            str(data.get("errors", [])[:1]))

        # 负例：仅 url 无 listing_data
        bad_in = copy.deepcopy(valid_in); bad_in.pop("listing_data")
        bi = T / "bad_input.json"; bi.write_text(json.dumps(bad_in, ensure_ascii=False), encoding="utf-8")
        rc, data, out, err = run_json(HERE / "validate_input.py", bi, "--json")
        rec("validate_input 拦截仅 url 无 listing_data", rc == 1 and any("缺少 listing_data" in e for e in data.get("errors", [])),
            str(data.get("errors", [])[:1]))

        # 告警：OCR 全空（PASS + warning）
        warn_in = copy.deepcopy(valid_in); warn_in["media_list"][0]["ocr_text"] = None
        wi = T / "warn_input.json"; wi.write_text(json.dumps(warn_in, ensure_ascii=False), encoding="utf-8")
        rc, data, out, err = run_json(HERE / "validate_input.py", wi, "--json")
        rec("validate_input OCR 全空给出告警但放行",
            rc == 0 and data.get("ok") is True and any("ocr_text=null" in w for w in data.get("warnings", [])),
            str(data.get("warnings", [])[:1]))

        # 取证完整性 R-CAP-02：截图不全（缺 full_page）告警 + --strict 拦截
        (ev / "shots" / "full_page.jpg").unlink()
        write_manifest(screenshots=["S01.jpg"])
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--evidence-dir", ev, "--json")
        rec("validate_input 截图不足给出 R-CAP-02 告警但非严格放行",
            rc == 0 and data.get("ok") is True and any("full_page.jpg" in w for w in data.get("warnings", [])),
            str(data.get("warnings", [])[:2]))
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--evidence-dir", ev, "--json", "--strict")
        rec("validate_input --strict 将 R-CAP-02 告警升级为错误",
            rc == 1 and any("[strict]" in e and "full_page.jpg" in e for e in data.get("errors", [])),
            str(data.get("errors", [])[:2]))
        (ev / "shots" / "full_page.jpg").write_bytes(b"fake-full")
        write_manifest()

        # 取证完整性 R-CAP-01：图片下载 error 告警 + --strict 拦截
        (ev / "images" / "index.json").write_text(json.dumps([{"file": "x.webp", "error": "timeout", "url": "https://example.com/x.webp"}], ensure_ascii=False), encoding="utf-8")
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--evidence-dir", ev, "--json")
        rec("validate_input 图片下载失败给出 R-CAP-01 告警",
            rc == 0 and data.get("ok") is True and any("R-CAP-01" in w for w in data.get("warnings", [])),
            str(data.get("warnings", [])[:2]))
        rc, data, out, err = run_json(HERE / "validate_input.py", fixtures / "valid_skill_input.json", "--evidence-dir", ev, "--json", "--strict")
        rec("validate_input --strict 将 R-CAP-01 告警升级为错误",
            rc == 1 and any("[strict]" in e and "R-CAP-01" in e for e in data.get("errors", [])),
            str(data.get("errors", [])[:2]))
        (ev / "images" / "index.json").write_text("[]", encoding="utf-8")

        # download_images.fetch 重试行为单元测试（mock urlopen，无网络）
        spec = importlib.util.spec_from_file_location("vendor_download_images", ROOT / "scripts" / "capture" / "download_images.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

        class _Resp:
            def __init__(self, b): self.b = b
            def read(self): return self.b
            def __enter__(self): return self
            def __exit__(self, *a): return False

        orig_open = mod.urllib.request.urlopen
        orig_sleep = mod.time.sleep
        mod.time.sleep = lambda *_: None
        calls = []

        def fake_urlopen(req, timeout=0):
            calls.append(timeout)
            if len(calls) < 3:
                raise TimeoutError("simulated transient timeout")
            return _Resp(b"fake-webp-bytes")

        mod.urllib.request.urlopen = fake_urlopen
        dest = T / "retry.webp"
        try:
            size = mod.fetch("https://example.invalid/x.webp", dest, attempts=4)
            ok_retry = size == len(b"fake-webp-bytes") and dest.read_bytes() == b"fake-webp-bytes" and len(calls) == 3
        except Exception:
            ok_retry = False
        rec("download_images.fetch 瞬时失败重试成功（第3次成功）", ok_retry, f"attempts={len(calls)}")

        calls2 = []

        def always_fail(req, timeout=0):
            calls2.append(timeout)
            raise TimeoutError("always fail")

        mod.urllib.request.urlopen = always_fail
        raised = False
        try:
            mod.fetch("https://example.invalid/y.webp", T / "fail.webp", attempts=4)
        except Exception:
            raised = True
        mod.urllib.request.urlopen = orig_open
        mod.time.sleep = orig_sleep
        rec("download_images.fetch 4次上限后抛错不静默", raised and len(calls2) == 4, f"attempts={len(calls2)}")

        # 4) 报告校验：valid fixture + score_calc
        rc, data, out, err = run_json(HERE / "validate_report.py", fixtures / "valid_report.json", "--json")
        rec("validate_report 正例（最新 Schema+业务一致性）",
            rc == 0 and data.get("ok") is True and not data.get("errors"),
            f"rc={rc} errors={data.get('errors', [])[:1]}")
        rc, data, out, err = run_json(HERE / "score_calc.py", fixtures / "valid_report.json", "--json")
        rec("score_calc 正例（分数与权重矩阵一致）", rc == 0 and data.get("ok") is True and not data.get("diffs"), f"rc={rc}")

        # 报告负例集合
        def expect_report_fail(tag, mutator, needle):
            rep = copy.deepcopy(valid_report)
            mutator(rep)
            fp = T / f"bad_report_{tag}.json"
            fp.write_text(json.dumps(rep, ensure_ascii=False), encoding="utf-8")
            rc, data, out, err = run_json(HERE / "validate_report.py", fp, "--json")
            errs = data.get("errors", []) if isinstance(data, dict) else []
            rec(f"validate_report 拦截[{tag}]", rc == 1 and any(needle in e for e in errs), str(errs[:1]))

        expect_report_fail("缺必填字段", lambda r: r.pop("advisory_disclaimer"), "advisory_disclaimer")
        expect_report_fail("额外字段", lambda r: r.__setitem__("execution_contract", {"x": 1}), "execution_contract")
        expect_report_fail("grade与规则不符", lambda r: r.__setitem__("grade", "PASS"), "grade='PASS'")
        expect_report_fail("P0无证据", lambda r: r["action_items"][0]["priority_basis"].__setitem__("evidence_verified", False), "evidence_verified=true")
        expect_report_fail("角色分被篡改", lambda r: r["role_scores"][0].__setitem__("score", 99.0), "role_scores.O")
        expect_report_fail("板块分被篡改", lambda r: r["dimensions"][0].__setitem__("dim_score", 2.0), "B1.dim_score")
        expect_report_fail("分层不匹配", lambda r: r["confirmation_package"]["layers"]["optimize"].clear(), "layers.optimize")
        expect_report_fail("禁止经营指标键", lambda r: r["score_breakdown"].__setitem__("ctr", 0.1), "ctr")

        # score_calc 负例
        bad_sc = copy.deepcopy(valid_report); bad_sc["role_scores"][0]["score"] = 99.0
        bs = T / "bad_score.json"; bs.write_text(json.dumps(bad_sc, ensure_ascii=False), encoding="utf-8")
        rc, data, out, err = run_json(HERE / "score_calc.py", bs, "--json")
        rec("score_calc 拦截被篡改角色分", rc == 1 and bool(data.get("diffs")), str(data.get("diffs", [])[:1]))

    ok_n = sum(1 for r in results if r["ok"])
    summary = {"ok": ok_n == len(results), "total": len(results), "passed": ok_n, "failed": len(results) - ok_n, "results": results}
    if a.report:
        Path(a.report).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if a.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"regression: {'PASS' if summary['ok'] else 'FAIL'} | total={summary['total']} passed={ok_n} failed={summary['failed']}")
        for r in results:
            print(("  [PASS] " if r["ok"] else "  [FAIL] ") + r["name"] + (f" | {r['detail']}" if not r["ok"] else ""))
    sys.exit(0 if summary["ok"] else 1)


if __name__ == "__main__":
    main()
