# -*- coding: utf-8 -*-
"""校验 tiktok-product-review 输出报告：JSON Schema + 硬错误定级/计数/分层/评分一致性。

用法：
  python scripts/validate_report.py <report.json> [--skill-json <skill.json>] [--json] [--skip-schema]

返回码：0=全部通过，1=存在错误（errors）；warnings 不影响返回码。
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SKILL_JSON = HERE.parent / "skill.json"

FORBIDDEN_KEYS = {
    "execution_contract", "operations", "callback_ref", "gray_release",
    "rollback_plan", "rollback_value", "execution_owner", "execution_channel",
    "m2_observation", "execution_policy", "confirmed_actions", "erp_context",
}
BUSINESS_METRIC_KEYS = {"ctr", "cvr", "return_rate", "refund_rate", "exposure", "conversion_rate"}
VALID_ROLE_CODES = ["O", "A", "T", "D", "U1", "U2", "U3"]
ROLE_SCORE_CODES = ["O", "A", "T", "D", "U1", "U2", "U3", "U"]
DIM_CODES = [f"B{i}" for i in range(1, 10)]
TOL = 0.11


def _t(v):
    return type(v).__name__


def _is_type(v, t):
    if t == "object":
        return isinstance(v, dict)
    if t == "array":
        return isinstance(v, list)
    if t == "string":
        return isinstance(v, str)
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "boolean":
        return isinstance(v, bool)
    if t == "null":
        return v is None
    return True


class SchemaChecker:
    def __init__(self, root_schema):
        self.root = root_schema
        self.errors = []

    def _resolve(self, ref):
        if not ref.startswith("#/"):
            return {}
        node = self.root
        for part in ref[2:].split("/"):
            node = node.get(part, {})
        return node

    def check(self, value, schema, path="$"):
        if not isinstance(schema, dict):
            return
        if "$ref" in schema:
            self.check(value, self._resolve(schema["$ref"]), path)
            return
        t = schema.get("type")
        if t:
            types = t if isinstance(t, list) else [t]
            if not any(_is_type(value, x) for x in types):
                self.errors.append(f"{path}: 类型应为 {t}，实际 {_t(value)}")
                return
        if "enum" in schema:
            if value not in schema["enum"]:
                self.errors.append(f"{path}: 值 {value!r} 不在枚举 {schema['enum']} 中")
        if isinstance(value, dict):
            for req in schema.get("required", []):
                if req not in value:
                    self.errors.append(f"{path}: 缺少必填字段 {req}")
            declared = schema.get("properties", {})
            if schema.get("additionalProperties") is False:
                for k in value:
                    if k not in declared:
                        self.errors.append(f"{path}: 不允许的额外字段 {k}")
            for k, subschema in declared.items():
                if k in value:
                    self.check(value[k], subschema, f"{path}.{k}")
        if isinstance(value, list) and "items" in schema:
            for i, item in enumerate(value):
                self.check(item, schema["items"], f"{path}[{i}]")


def _walk_forbidden(node, path, found):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS:
                found.append(f"{path}.{k}（禁止输出字段）")
            if k.lower() in BUSINESS_METRIC_KEYS:
                found.append(f"{path}.{k}（经营指标不在评审范围）")
            _walk_forbidden(v, f"{path}.{k}", found)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_forbidden(v, f"{path}[{i}]", found)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def validate_report(report, skill):
    errors, warnings = [], []
    sc = skill.get("scoring_config", {})
    board_weights = {k: v["weight"] for k, v in sc.get("board_weights", {}).items()}
    role_weights = {b: v["weights"] for b, v in sc.get("board_role_weights", {}).items()}
    owners = {b: v["owner"] for b, v in sc.get("board_role_weights", {}).items()}
    valid_rule_ids = set()
    for tier, spec in sc.get("priority_rules", {}).items():
        if isinstance(spec, dict):
            for r in spec.get("rule_ids", []):
                if isinstance(r, dict) and r.get("id"):
                    valid_rule_ids.add(r["id"])

    # --- Schema ---
    checker = SchemaChecker(skill)
    checker.check(report, skill.get("output_schema", {}))
    errors.extend(checker.errors)

    # --- 禁止字段 / 经营指标 ---
    found = []
    _walk_forbidden(report, "$", found)
    errors.extend(found)

    # --- 顶层值约束 ---
    if report.get("schema_version") != skill.get("version"):
        warnings.append(f"schema_version={report.get('schema_version')!r} 与 skill.json version={skill.get('version')!r} 不一致")
    if report.get("grading_basis") != "hard_error_rules_v052":
        errors.append("grading_basis 必须为 hard_error_rules_v052")
    disc = report.get("advisory_disclaimer")
    if not isinstance(disc, str) or not disc.strip():
        errors.append("advisory_disclaimer 不得为空")

    actions = report.get("action_items") if isinstance(report.get("action_items"), list) else []
    amap = {}
    for i, a in enumerate(actions):
        if not isinstance(a, dict):
            continue
        aid = a.get("action_id")
        if aid in amap:
            errors.append(f"action_items 重复 action_id: {aid}")
        amap[aid] = a
        p = a.get("priority")
        basis = a.get("priority_basis") if isinstance(a.get("priority_basis"), dict) else {}
        rule_id = basis.get("rule_id")
        if valid_rule_ids and rule_id not in valid_rule_ids:
            errors.append(f"action {aid}: priority_basis.rule_id={rule_id!r} 不在 skill.json priority_rules 中")
        if p in ("P0", "P1", "P2") and isinstance(rule_id, str) and not rule_id.startswith(p + "-"):
            errors.append(f"action {aid}: priority={p} 与 rule_id={rule_id} 前缀不一致")
        if p == "P0":
            if basis.get("evidence_verified") is not True:
                errors.append(f"action {aid}: P0 必须 priority_basis.evidence_verified=true（证据门）")
            if basis.get("hard_error") is not True:
                errors.append(f"action {aid}: P0 必须 priority_basis.hard_error=true")
        if p in ("P1", "P2") and basis.get("hard_error") is True:
            errors.append(f"action {aid}: {p} 不应标记 hard_error=true")
        if p == "P0" and a.get("status") == "rejected":
            conf = a.get("confirmation") if isinstance(a.get("confirmation"), dict) else {}
            if not str(conf.get("reason") or "").strip():
                errors.append(f"action {aid}: 人工 reject P0 必须在 confirmation.reason 写明理由")
        if a.get("idempotency_key") and a.get("idempotency_key") != aid:
            errors.append(f"action {aid}: idempotency_key 必须等于 action_id")
        if a.get("status") == "accepted" and a.get("recommended_channel") is None:
            warnings.append(f"action {aid}: accepted 但缺少 recommended_channel")

    def count_priority(p):
        return sum(1 for a in actions if isinstance(a, dict) and a.get("priority") == p)

    def is_blocking_p0(a):
        return a.get("priority") == "P0" and a.get("status") != "rejected" and a.get("dispute_status") != "arbitrated_rejected"

    p0_count, p1_count, p2_count = count_priority("P0"), count_priority("P1"), count_priority("P2")
    blocking_p0 = sum(1 for a in actions if isinstance(a, dict) and is_blocking_p0(a))
    red_line = sum(1 for a in actions if isinstance(a, dict) and a.get("priority") == "P0"
                   and (a.get("priority_basis") or {}).get("rule_id") == "P0-RED-LINE")
    key_fact = sum(1 for a in actions if isinstance(a, dict) and a.get("priority") == "P0"
                   and (a.get("priority_basis") or {}).get("rule_id") == "P0-FACT-CONFLICT")

    # --- hard_error_summary 计数 ---
    hes = report.get("hard_error_summary") if isinstance(report.get("hard_error_summary"), dict) else {}
    expected_counts = {
        "p0_count": p0_count, "p1_count": p1_count, "p2_count": p2_count,
        "blocking_p0_count": blocking_p0, "red_line_count": red_line, "key_fact_conflict_count": key_fact,
    }
    for k, v in expected_counts.items():
        if k in hes and hes[k] != v:
            errors.append(f"hard_error_summary.{k}={hes[k]!r} 与 action_items 复算值 {v} 不一致")

    # --- grade 硬错误规则 ---
    expected_grade = "REJECT" if blocking_p0 > 0 else ("WARN" if p1_count > 0 else "PASS")
    if report.get("grade") != expected_grade:
        errors.append(f"grade={report.get('grade')!r} 与硬错误规则复算值 {expected_grade!r} 不一致"
                      f"（blocking_p0={blocking_p0}, p1={p1_count}）")
    score_total = report.get("score_total")
    if _num(score_total):
        band = "PASS" if score_total >= 80 else ("WARN" if score_total >= 60 else "REJECT")
        if hes.get("score_band_reference") != band:
            errors.append(f"hard_error_summary.score_band_reference={hes.get('score_band_reference')!r} 应为 {band!r}（score_total={score_total}）")
        mismatch = band != report.get("grade")
        if hes.get("grade_score_band_mismatch") is not mismatch:
            errors.append(f"hard_error_summary.grade_score_band_mismatch 应为 {mismatch}")
    else:
        errors.append("score_total 缺失或不是数值")

    # --- confirmation_package 分层/分组/计数 ---
    cp = report.get("confirmation_package") if isinstance(report.get("confirmation_package"), dict) else {}
    if cp.get("package_type") != "standard":
        errors.append(f"confirmation_package.package_type 新输出必须为 standard，实际 {cp.get('package_type')!r}")
    if cp.get("grading_basis") != "hard_error_rules_v052":
        errors.append("confirmation_package.grading_basis 必须为 hard_error_rules_v052")
    layers = cp.get("layers") if isinstance(cp.get("layers"), dict) else {}
    must_fix, optimize = layers.get("must_fix"), layers.get("optimize")
    if isinstance(must_fix, list) and isinstance(optimize, list):
        exp_must = {a.get("action_id") for a in actions if isinstance(a, dict) and a.get("priority") in ("P0", "P1")}
        exp_opt = {a.get("action_id") for a in actions if isinstance(a, dict) and a.get("priority") == "P2"}
        if len(must_fix) != len(set(must_fix)):
            errors.append("layers.must_fix 存在重复 action_id")
        if len(optimize) != len(set(optimize)):
            errors.append("layers.optimize 存在重复 action_id")
        if set(must_fix) != exp_must:
            errors.append(f"layers.must_fix 应等于 P0/P1 action_ids（缺 {sorted(exp_must - set(must_fix))}，多 {sorted(set(must_fix) - exp_must)}）")
        if set(optimize) != exp_opt:
            errors.append(f"layers.optimize 应等于 P2 action_ids（缺 {sorted(exp_opt - set(optimize))}，多 {sorted(set(optimize) - exp_opt)}）")
    groups = cp.get("groups") if isinstance(cp.get("groups"), dict) else {}
    seen = {}
    for gname in ("fix_now", "test_first", "need_asset_or_offline", "defer"):
        ids = groups.get(gname) or []
        if not isinstance(ids, list):
            continue
        for aid in ids:
            if aid not in amap:
                errors.append(f"groups.{gname} 引用了不存在的 action_id {aid}")
            if aid in seen:
                errors.append(f"action {aid} 同时出现在 groups.{seen[aid]} 与 groups.{gname}")
            seen[aid] = gname
    for aid in amap:
        if aid not in seen:
            warnings.append(f"action {aid} 未归入 confirmation_package.groups 任何一组")
    summ = cp.get("summary") if isinstance(cp.get("summary"), dict) else {}
    exp_summary = {
        "total": len(actions), "must_fix_count": p0_count + p1_count,
        "optimize_count": p2_count, "blocking_p0_count": blocking_p0,
    }
    for k, v in exp_summary.items():
        if k in summ and summ[k] != v:
            errors.append(f"confirmation_package.summary.{k}={summ[k]!r} 应为 {v}")

    # --- dimensions: 9 板块 x 7 角色 + user_coverage ---
    dims = report.get("dimensions") if isinstance(report.get("dimensions"), list) else []
    codes = [d.get("dim_code") for d in dims if isinstance(d, dict)]
    if len(dims) != 9 or sorted(codes) != DIM_CODES:
        errors.append(f"dimensions 必须恰好包含 B1-B9 九条且不重复，实际 {codes}")
    weighted_sum = 0.0
    weighted_ok = True
    board_scores = {}
    role_board_scores = {r: [] for r in VALID_ROLE_CODES}
    for d in dims:
        if not isinstance(d, dict):
            continue
        b = d.get("dim_code")
        if b not in DIM_CODES:
            continue
        if _num(d.get("weight")) and b in board_weights and abs(d["weight"] - board_weights[b]) > 1e-6:
            errors.append(f"{b}.weight={d['weight']} 应为 {board_weights[b]}")
        if b in owners and d.get("owner_role") != owners[b]:
            errors.append(f"{b}.owner_role={d.get('owner_role')!r} 应为 {owners[b]!r}")
        status = d.get("board_status")
        reviews = d.get("role_board_reviews") if isinstance(d.get("role_board_reviews"), list) else []
        rcodes = [x.get("role_code") for x in reviews if isinstance(x, dict)]
        if len(reviews) != 7 or sorted(rcodes) != sorted(VALID_ROLE_CODES):
            errors.append(f"{b}.role_board_reviews 必须含 7 个角色各一条 O/A/T/D/U1/U2/U3，实际 {rcodes}")
        recomputed = None
        if status != "na" and b in role_weights:
            num = den = 0.0
            for x in reviews:
                if not isinstance(x, dict):
                    continue
                r = x.get("role_code")
                if r not in role_weights[b]:
                    continue
                w = role_weights[b][r]
                if _num(x.get("weight")) and abs(x["weight"] - w) > 1e-6:
                    errors.append(f"{b}/{r}.weight={x['weight']} 应为 {w}")
                s = x.get("score")
                if _num(s) and x.get("advisory") is not True:
                    if not (0 <= s <= 10):
                        errors.append(f"{b}/{r}.score={s} 超出 0-10")
                    num += w * s
                    den += w
                    role_board_scores[r].append((b, s, w))
                elif s is None:
                    pass
                elif not _num(s):
                    errors.append(f"{b}/{r}.score 类型非法: {s!r}")
            if den > 0:
                recomputed = round(num / den, 4)
        if recomputed is not None and _num(d.get("dim_score")) and abs(d["dim_score"] - recomputed) > TOL:
            errors.append(f"{b}.dim_score={d.get('dim_score')} 与角色加权复算值 {recomputed} 不一致")
            weighted_ok = False
        if recomputed is not None:
            board_scores[b] = recomputed
        for k in ("U1", "U2", "U3"):
            cov = (d.get("user_coverage") or {}).get(k) if isinstance(d.get("user_coverage"), dict) else None
            if not isinstance(cov, dict):
                errors.append(f"{b}.user_coverage.{k} 缺失")
            elif cov.get("covered") is False:
                aid = cov.get("action_id")
                if not aid:
                    warnings.append(f"{b}.user_coverage.{k}.covered=false 但未填 action_id")
                elif aid not in amap:
                    errors.append(f"{b}.user_coverage.{k}.action_id={aid} 不在 action_items 中")
        if _num(d.get("weighted_score")):
            weighted_sum += d["weighted_score"]
    if _num(score_total) and weighted_ok and any(isinstance(d, dict) and _num(d.get("weighted_score")) for d in dims):
        if abs(weighted_sum - score_total) > TOL:
            errors.append(f"dimensions[].weighted_score 合计 {round(weighted_sum, 4)} 与 score_total={score_total} 不一致")

    # --- role_scores 8 条 + U 均值 ---
    rs = report.get("role_scores") if isinstance(report.get("role_scores"), list) else []
    rcodes = [x.get("role_code") for x in rs if isinstance(x, dict)]
    if len(rs) != 8 or sorted(rcodes) != sorted(ROLE_SCORE_CODES):
        errors.append(f"role_scores 必须恰好 8 条 O/A/T/D/U1/U2/U3/U，实际 {rcodes}")
    rmap = {x.get("role_code"): x for x in rs if isinstance(x, dict)}
    for r in ROLE_SCORE_CODES[:7]:
        if r in rmap and _num(rmap[r].get("score")):
            num = den = 0.0
            for b, s, w in role_board_scores.get(r, []):
                num += board_weights.get(b, 0) * (w / 100.0) * (s / 10.0)
                den += board_weights.get(b, 0) * (w / 100.0)
            if den > 0:
                calc = round(100.0 * num / den, 4)
                if abs(rmap[r]["score"] - calc) > TOL:
                    errors.append(f"role_scores.{r}={rmap[r]['score']} 与 W_b×w 复算值 {calc} 不一致")
    u_items = [rmap.get(k) for k in ("U1", "U2", "U3", "U")]
    if all(isinstance(x, dict) and _num(x.get("score")) for x in u_items):
        u_mean = (u_items[0]["score"] + u_items[1]["score"] + u_items[2]["score"]) / 3.0
        if abs(u_items[3]["score"] - u_mean) > TOL:
            errors.append(f"role_scores.U={u_items[3]['score']} 应为 (U1+U2+U3)/3={round(u_mean, 4)}")

    # --- disputed 保留 P0 ---
    retired = {a.get("action_id") for a in actions if isinstance(a, dict) and a.get("dispute_status") == "disputed_retained"}
    listed = set()
    for db in report.get("disputed_boards") or []:
        if not isinstance(db, dict):
            continue
        for aid in db.get("retained_p0_action_ids") or []:
            listed.add(aid)
            if aid not in amap:
                errors.append(f"disputed_boards.retained_p0_action_ids 引用不存在的 action {aid}")
            elif amap[aid].get("priority") != "P0":
                errors.append(f"disputed_boards.retained_p0_action_ids 中 {aid} 不是 P0")
        if db.get("p0_auto_revoked_by_score_gap") not in (False, None):
            errors.append("disputed_boards.p0_auto_revoked_by_score_gap 必须为 false")
    for aid in retired - listed:
        errors.append(f"action {aid} 标记 disputed_retained 但未出现在任何 disputed_boards.retained_p0_action_ids 中")

    # --- issues 引用 ---
    for i, it in enumerate(report.get("issues") or []):
        if isinstance(it, dict) and it.get("action_id") and it["action_id"] not in amap:
            errors.append(f"issues[{i}].action_id={it['action_id']} 不在 action_items 中")

    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "computed": {"p0_count": p0_count, "p1_count": p1_count, "p2_count": p2_count,
                         "blocking_p0_count": blocking_p0, "red_line_count": red_line,
                         "key_fact_conflict_count": key_fact, "expected_grade": expected_grade}}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="校验 tiktok-product-review 输出报告")
    ap.add_argument("report", help="报告 JSON 文件路径（如 reviews/REV-001.json）")
    ap.add_argument("--skill-json", default=str(DEFAULT_SKILL_JSON))
    ap.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    ap.add_argument("--skip-schema", action="store_true", help="跳过 JSON Schema 结构校验，仅做业务一致性校验")
    a = ap.parse_args()
    report = json.loads(Path(a.report).read_text(encoding="utf-8"))
    skill = json.loads(Path(a.skill_json).read_text(encoding="utf-8"))
    if a.skip_schema:
        skill = dict(skill)
        skill["output_schema"] = {"type": "object"}
    res = validate_report(report, skill)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"校验对象: {a.report}")
        print(f"结论: {'PASS' if res['ok'] else 'FAIL'} | errors={len(res['errors'])} warnings={len(res['warnings'])}")
        print("复算:", json.dumps(res["computed"], ensure_ascii=False))
        for e in res["errors"]:
            print("  [ERROR]", e)
        for w in res["warnings"]:
            print("  [WARN]", w)
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
