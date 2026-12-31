# -*- coding: utf-8 -*-
"""按 skill.json 的 9×7 权重矩阵复算板块分、总分与角色分，并与报告中的数值逐项比对。

用法：
  python scripts/score_calc.py <report.json> [--skill-json <skill.json>] [--write] [--json]

说明：
- 权重一律取自 skill.json（不信任报告里的 weight 字段）；报告权重不一致会同时提示。
- 板块整块 N/A（board_status=na）时按 W_b' = W_b / (100 - W_na) × 100 归一化。
- 角色在板块子项全 N/A（score=null）或 advisory=true 时不计入该板块加权。
- --write：把复算得到的 dim_score / effective_weight / weighted_score / score_total / role_scores[].score 写回报告（不改 grade、action_items 等结论字段）。
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SKILL_JSON = HERE.parent / "skill.json"
ROLES = ["O", "A", "T", "D", "U1", "U2", "U3"]
ROLE_OUT = ROLES + ["U"]


def calc(report, skill):
    sc = skill["scoring_config"]
    board_w = {k: v["weight"] for k, v in sc["board_weights"].items()}
    role_w = {b: v["weights"] for b, v in sc["board_role_weights"].items()}
    dims = [d for d in report.get("dimensions", []) if isinstance(d, dict) and d.get("dim_code") in board_w]
    na_boards = {d["dim_code"] for d in dims if d.get("board_status") == "na"}
    w_na = sum(board_w[b] for b in na_boards)
    factor = 100.0 / (100.0 - w_na) if w_na < 100 else 0.0

    board_scores = {}
    board_details = {}
    effective_w = {}
    for d in dims:
        b = d["dim_code"]
        eff = 0.0 if b in na_boards else board_w[b] * factor
        effective_w[b] = eff
        if b in na_boards:
            continue
        num = den = 0.0
        for x in d.get("role_board_reviews") or []:
            if not isinstance(x, dict):
                continue
            r = x.get("role_code")
            s = x.get("score")
            if r not in ROLES or not isinstance(s, (int, float)) or isinstance(s, bool):
                continue
            if x.get("advisory") is True:
                continue
            w = role_w.get(b, {}).get(r, 0)
            if w <= 0:
                continue
            num += w * s
            den += w
        if den > 0:
            s_b = round(num / den, 4)
            board_scores[b] = s_b
            board_details[b] = {
                "dim_score": s_b,
                "effective_weight": round(eff, 4),
                "weighted_score": round(eff * s_b / 10.0, 4),
                "weight_sum": den,
            }

    total = round(sum(v["weighted_score"] for v in board_details.values()), 4)

    # 角色分：100 × Σ_b W_b × (w/100) × (score/10) / Σ_b W_b × (w/100)
    role_scores = {}
    for r in ROLES:
        num = den = 0.0
        for d in dims:
            b = d["dim_code"]
            if b in na_boards or b not in role_w:
                continue
            for x in d.get("role_board_reviews") or []:
                if not isinstance(x, dict) or x.get("role_code") != r:
                    continue
                s = x.get("score")
                if not isinstance(s, (int, float)) or isinstance(s, bool) or x.get("advisory") is True:
                    continue
                w = role_w[b].get(r, 0)
                if w <= 0:
                    continue
                num += board_w[b] * (w / 100.0) * (s / 10.0)
                den += board_w[b] * (w / 100.0)
                break
        if den > 0:
            role_scores[r] = round(100.0 * num / den, 4)
    if all(k in role_scores for k in ("U1", "U2", "U3")):
        role_scores["U"] = round((role_scores["U1"] + role_scores["U2"] + role_scores["U3"]) / 3.0, 4)

    return {"board_details": board_details, "effective_weights": {k: round(v, 4) for k, v in effective_w.items()},
            "score_total": total, "role_scores": role_scores, "normalization_factor": round(factor, 4),
            "na_boards": sorted(na_boards)}


def compare(report, calc_res, tol=0.11):
    diffs = []
    for d in report.get("dimensions", []):
        if not isinstance(d, dict):
            continue
        b = d.get("dim_code")
        det = calc_res["board_details"].get(b)
        if not det:
            if d.get("board_status") == "na":
                continue
            diffs.append(f"{b}: 报告缺失可复算的角色评分或权重")
            continue
        if isinstance(d.get("dim_score"), (int, float)) and abs(d["dim_score"] - det["dim_score"]) > tol:
            diffs.append(f"{b}.dim_score 报告={d['dim_score']} 复算={det['dim_score']}")
        if isinstance(d.get("effective_weight"), (int, float)) and abs(d["effective_weight"] - det["effective_weight"]) > tol:
            diffs.append(f"{b}.effective_weight 报告={d['effective_weight']} 复算={det['effective_weight']}")
        if isinstance(d.get("weighted_score"), (int, float)) and abs(d["weighted_score"] - det["weighted_score"]) > tol:
            diffs.append(f"{b}.weighted_score 报告={d['weighted_score']} 复算={det['weighted_score']}")
    if isinstance(report.get("score_total"), (int, float)) and abs(report["score_total"] - calc_res["score_total"]) > tol:
        diffs.append(f"score_total 报告={report['score_total']} 复算={calc_res['score_total']}")
    rmap = {x.get("role_code"): x for x in report.get("role_scores", []) if isinstance(x, dict)}
    for r, v in calc_res["role_scores"].items():
        rep = (rmap.get(r) or {}).get("score")
        if isinstance(rep, (int, float)) and abs(rep - v) > tol:
            diffs.append(f"role_scores.{r} 报告={rep} 复算={v}")
    return diffs


def write_back(report, calc_res):
    for d in report.get("dimensions", []):
        if not isinstance(d, dict):
            continue
        b = d.get("dim_code")
        det = calc_res["board_details"].get(b)
        if not det:
            continue
        d["dim_score"] = det["dim_score"]
        d["effective_weight"] = det["effective_weight"]
        d["weighted_score"] = det["weighted_score"]
    report["score_total"] = calc_res["score_total"]
    rmap = {x.get("role_code"): x for x in report.get("role_scores", []) if isinstance(x, dict)}
    for r, v in calc_res["role_scores"].items():
        if r in rmap:
            rmap[r]["score"] = v
    return report


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="按 skill.json 权重矩阵复算并核对报告分数")
    ap.add_argument("report")
    ap.add_argument("--skill-json", default=str(DEFAULT_SKILL_JSON))
    ap.add_argument("--write", action="store_true", help="将复算值写回报告（仅分值字段）")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    p = Path(a.report)
    report = json.loads(p.read_text(encoding="utf-8"))
    skill = json.loads(Path(a.skill_json).read_text(encoding="utf-8"))
    res = calc(report, skill)
    diffs = compare(report, res)
    if a.write:
        write_back(report, res)
        p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        diffs = []
    out = {"ok": not diffs, "calc": res, "diffs": diffs, "written": bool(a.write)}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"复算对象: {a.report}")
        print(f"板块分: " + ", ".join(f"{b}={v['dim_score']}" for b, v in res["board_details"].items()))
        print(f"总分: {res['score_total']} | N/A板块: {res['na_boards'] or '无'} | 归一化系数: {res['normalization_factor']}")
        print("角色分: " + ", ".join(f"{k}={v}" for k, v in res["role_scores"].items()))
        if a.write:
            print("已写回复算值（仅 dim_score/effective_weight/weighted_score/score_total/role_scores）")
        for d in diffs:
            print("  [DIFF]", d)
        print("结论:", "一致" if not diffs else f"存在 {len(diffs)} 处不一致")
    sys.exit(0 if not diffs else 1)


if __name__ == "__main__":
    main()
