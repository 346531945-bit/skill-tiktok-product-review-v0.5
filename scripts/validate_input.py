# -*- coding: utf-8 -*-
"""校验 tiktok-product-review 的输入 skill_input.json（input_schema + 证据包一致性）。

用法：
  python scripts/validate_input.py <skill_input.json> [--evidence-dir <evidence_dir>]
                                   [--skill-json <skill.json>] [--json] [--strict]
返回码：0=无 errors（warnings 不影响；--strict 时任一 warning 升级为 error），1=存在 errors。
取证完整性规则见 references/m2_capture_workflow.md：R-CAP-01 图片下载重试/失败记录、R-CAP-02 截图证据完整性。
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SKILL_JSON = HERE.parent / "skill.json"
sys.path.insert(0, str(HERE))
from validate_report import SchemaChecker  # noqa: E402


def _load_manifest(ed):
    p = ed / "manifest.json"
    if not p.exists():
        return None, None
    try:
        return json.loads(p.read_text(encoding="utf-8")), None
    except Exception as exc:
        return None, str(exc)


def validate_input(data, skill, evidence_dir=None, strict=False):
    errors, warnings = [], []
    schema = skill.get("input_schema", {})
    chk = SchemaChecker(skill)
    chk.check(data, schema, "$")
    errors.extend(chk.errors)

    mode = data.get("review_mode")
    site = data.get("site_code")
    url = data.get("url")
    ld = data.get("listing_data")
    ds = data.get("data_source", "structured")
    media = data.get("media_list")
    live = data.get("live_snapshot")

    if not url and not ld:
        errors.append("url 与 listing_data 至少提供一个")
    if not isinstance(ld, dict) or not ld:
        errors.append("缺少 listing_data：至少需要结构化产品信息；仅给 URL 时请先运行 scripts/capture/pipeline.py 生成 skill_input.json")
    else:
        title = ld.get("title")
        if not isinstance(title, str) or not title.strip():
            errors.append("listing_data.title 为空：无法进行标题与内容评审")
        if "sku_list" in ld and not isinstance(ld.get("sku_list"), list):
            errors.append("listing_data.sku_list 必须为数组")
    if media is not None and not isinstance(media, list):
        errors.append("media_list 必须为数组")
    elif isinstance(media, list):
        bad = [i for i, m in enumerate(media) if not isinstance(m, dict)]
        if bad:
            errors.append(f"media_list[{bad[0]}] 不是对象")
    if ds == "page_audit" and not url:
        warnings.append("data_source=page_audit 但缺少 url，页面证据无法溯源")
    if ds == "page_audit" and not data.get("_provenance"):
        warnings.append("page_audit 输入未附 _provenance：字段 JSON 路径映射缺失，追溯性下降")
    if mode == "M2":
        if not isinstance(live, dict) or not live:
            warnings.append("M2 缺少 live_snapshot：评价/评分/销量/买家秀等只能按 missing_data 处理")
        if not isinstance(media, list) or not media:
            warnings.append("M2 缺少 media_list：无图片素材证据（B1/B2 及 OCR 无法覆盖）")
    if isinstance(media, list) and media:
        ocr_n = sum(1 for m in media if isinstance(m, dict) and isinstance(m.get("ocr_text"), str) and m["ocr_text"].strip())
        if ds == "page_audit" and ocr_n == 0:
            warnings.append("page_audit 的 media_list 均为 ocr_text=null：若图片含尺码表/成分/宣称，必须人工视觉判读回填")

    stats = {
        "mode": mode, "site_code": site, "data_source": ds,
        "has_url": bool(url), "has_listing_data": isinstance(ld, dict),
        "media_count": len(media) if isinstance(media, list) else 0,
        "media_with_ocr": sum(1 for m in media if isinstance(m, dict) and isinstance(m.get("ocr_text"), str) and m["ocr_text"].strip()) if isinstance(media, list) else 0,
        "sku_count": len(ld.get("sku_list", [])) if isinstance(ld, dict) and isinstance(ld.get("sku_list"), list) else 0,
    }

    if evidence_dir:
        ed = Path(evidence_dir)
        if not ed.exists():
            errors.append(f"evidence_dir 不存在: {ed}")
        else:
            for rel in ("manifest.json", "dom.html", "scripts/embedded___MODERN_ROUTER_DATA__.json"):
                if not (ed / rel).exists():
                    errors.append(f"证据包缺少必需文件 {rel}（{ed}）")
            manifest, merr = _load_manifest(ed)
            if merr:
                errors.append(f"manifest.json 解析失败: {merr}")
            elif manifest:
                if manifest.get("challenge_page") is True:
                    errors.append("manifest.challenge_page=true：证据包是 PoW 挑战页，禁止用于评审")
                if manifest.get("review_mode") and manifest["review_mode"] != mode:
                    errors.append(f"review_mode 与 manifest 不一致：input={mode}, manifest={manifest.get('review_mode')}")
                if manifest.get("site_code") and manifest["site_code"] != site:
                    errors.append(f"site_code 与 manifest 不一致：input={site}, manifest={manifest.get('site_code')}")
                if url and manifest.get("url"):
                    norm = lambda u: str(u).rstrip("/")
                    if norm(url) != norm(manifest["url"]):
                        warnings.append("输入 url 与 manifest.url 不完全一致，请确认是否为同一商品页")
            src_files = data.get("source_files")
            if isinstance(src_files, dict):
                for k, rel in src_files.items():
                    if isinstance(rel, str) and rel and not (ed / rel).exists():
                        warnings.append(f"source_files.{k}={rel} 在证据包中不存在")
            if isinstance(media, list) and media and not (ed / "images" / "index.json").exists():
                warnings.append("证据包缺少 images/index.json，media_list 本地文件映射可能不完整")

            # 取证完整性 R-CAP-02：截图证据（manifest.screenshots 必须列出，且含全页/内层滚动）
            if manifest:
                shots = manifest.get("screenshots")
                if not isinstance(shots, list) or not shots:
                    errors.append("manifest.screenshots 为空：缺少视觉证据截图（R-CAP-02）")
                else:
                    missing_shots = [n for n in shots if not isinstance(n, str) or not (ed / "shots" / n).exists()]
                    if missing_shots:
                        errors.append(f"manifest.screenshots 列出的截图不存在: {missing_shots[:5]}")
                    view_shots = [n for n in shots if isinstance(n, str) and n.startswith("S")]
                    has_full = "full_page.jpg" in shots or (ed / "shots" / "full_page.jpg").exists()
                    has_inner = any(isinstance(n, str) and re.match(r"I\d+\.jpg$", n) for n in shots)
                    if not has_full:
                        warnings.append("取证完整性(R-CAP-02)：缺少 full_page.jpg 全页截图")
                    if len(view_shots) <= 1 and not has_inner:
                        warnings.append("取证完整性(R-CAP-02)：仅有 1 张视口截图且无内层滚动截图 I*.jpg，视觉证据可能不足")

            # 取证完整性 R-CAP-01：图片下载失败记录
            img_idx = ed / "images" / "index.json"
            if img_idx.exists():
                try:
                    idx = json.loads(img_idx.read_text(encoding="utf-8"))
                    if isinstance(idx, list):
                        errs = [str(x.get("file") or x.get("url") or "?") for x in idx
                                if isinstance(x, dict) and x.get("error")]
                        if errs:
                            warnings.append(f"取证完整性(R-CAP-01)：images/index.json 有 {len(errs)} 张图片下载失败: {', '.join(errs[:5])}；请重试 download_images.py，仍失败按证据缺失处理")
                except Exception as exc:
                    warnings.append(f"images/index.json 解析失败: {exc}")

    if strict and warnings:
        errors.extend("[strict] " + w for w in warnings)
        warnings = []
    return {"ok": not errors, "errors": errors, "warnings": warnings, "stats": stats, "strict": bool(strict)}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="校验 tiktok-product-review 输入 skill_input.json")
    ap.add_argument("input", help="skill_input.json 路径")
    ap.add_argument("--evidence-dir", default=None, help="证据包目录（可选，校验文件完整性与 mode/site 一致性）")
    ap.add_argument("--skill-json", default=str(DEFAULT_SKILL_JSON))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="把 warnings（OCR 未回填/图片下载失败/截图不完整）升级为 errors")
    a = ap.parse_args()
    data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    skill = json.loads(Path(a.skill_json).read_text(encoding="utf-8"))
    res = validate_input(data, skill, a.evidence_dir, strict=a.strict)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"校验对象: {a.input}")
        print(f"结论: {'PASS' if res['ok'] else 'FAIL'} | errors={len(res['errors'])} warnings={len(res['warnings'])}")
        print("统计:", json.dumps(res["stats"], ensure_ascii=False))
        for e in res["errors"]:
            print("  [ERROR]", e)
        for w in res["warnings"]:
            print("  [WARN]", w)
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
