# M2 内嵌只读取证流程（vendor 自 tiktok-listing-capture）

> 适用：`tiktok-product-review` 的 M2（线上已上架链接诊断）仅拿到商品 URL、尚无证据包时。
> 若已有 `evidence/.../skill_input.json`（无论来自本内嵌模块还是独立 `tiktok-listing-capture`），**直接跳到评审**，不要重复抓取。
> 本流程只获取页面事实；评分、硬错误定级、建议单仍由 `prompt.md` 与 `skill.json` 规则完成。

## 1. 环境前置

- Python 3.10+，依赖 `playwright` 与 `Pillow`（缺失执行 `python -m pip install playwright pillow`）。
- 本机已安装 Chrome（取证脚本使用 `channel="chrome"`，不另行下载浏览器）。
- 目标站点区域网络出口可用；首次会话必须由人工在真实浏览器完成 PoW 挑战与登录，脚本不绕过验证。
- 无浏览器/无网络环境：不要用截图肉眼拼字段，改为让外部采集能力产出证据包后传入。

## 2. 会话准备

**方式 A（推荐）**：Agent 启动带调试端口的独立 Chrome，用户只在窗口内完成一次验证：

```bash
"/c/Program Files/Google/Chrome/Application/chrome.exe" --remote-debugging-port=9222 \
  --user-data-dir="<workspace>/.workbuddy/collector-profile" --start-maximized \
  "https://shop.tiktok.com/<region>/pdp/<slug>/<product_id>"
```

调试窗口内不要保留其他标签页：`attach` 固定作用于第一个页签 `contexts[0].pages[0]`，多余标签页可能被误导航。独立 profile 与用户日常 Chrome 完全隔离。

**方式 B**：`python "<skill>/scripts/capture/collector.py" --root "<workspace>" init`，人工在打开的窗口完成验证后回终端按 Enter 保存会话。

## 3. 一键取证（阶段 1：采集与初装）

```bash
python "<skill>/scripts/capture/pipeline.py" attach "<url>" --mode M2 --root "<workspace>"
```

- `attach` 接管 CDP 9222 窗口；`collect` 自行启动独立 profile（需先 `init`）。
- 流水线按序执行：`collector.py` → `download_images.py` → `build_skill_input.py` → `field_audit.py` → `make_summary.py`。
- 产出目录 `<workspace>/evidence/TT_US_M2_<product_id>_<timestamp>/`（**目录前缀固定 `TT_US_`，不随站点区域变化，真实站点以 `manifest.json` 的 `site_code` 为准**），包含：
  `dom.html`、`visible_text.txt`、`scripts/embedded___MODERN_ROUTER_DATA__.json`、`network/resp_*.json`、`shots/S*.jpg`（首屏）、`shots/I*.jpg`（内层滚动容器逐屏）、`shots/full_page.jpg`（全页截图）、`provenance.jsonl`、`manifest.json`、`images/`、`field_audit.html/.json`、`summary.html`、`skill_input.json`（含 `_provenance` 路径映射）。
- `download_images.py` 对每张图片的超时/SSL 握手等瞬时错误自动重试 4 次（25s 超时 + 线性退避）；仍失败的图片记录 `error` 不中断流程，可在 `images/index.json` 查看。
- `collector.py` 在视口滚动无位移时自动寻找内层滚动容器逐屏截图，并始终尝试输出 `full_page.jpg` 全页截图。
- 快速核对：`python "<skill>/scripts/capture/collector.py" verify "<evidence_dir>"`。

## 4. 补齐图内文字（阶段 2，强制，不可省略）

1. 生成拼图：

   ```bash
   python "<skill>/scripts/capture/make_ocr_sheets.py" "<evidence_dir>"
   python "<skill>/scripts/capture/make_ocr_sheets.py" "<evidence_dir>" --category "SKU 颜色图,买家秀"
   ```

   默认只处理「主图/轮播图」「详情长图」；SKU 色图/买家秀需显式指定 `--category`。

2. 逐张视觉判读图内尺码表、材质/功效宣称、促销角标与使用说明，将原文回填到 `<evidence_dir>/skill_input.json` 的 `media_list[i].ocr_text`，并在同一项记录 `ocr_source`（如 `visual_read:ocr_sheets/main_1.jpg`）；确认为纯图片、无文字的项保留 `null`。此步是发现 B1/B2 图内冲突与无依据宣称的唯一途径。

3. **回填后不要重跑 `pipeline.py` 或 `build_skill_input.py`**：二者会重新生成 `skill_input.json` 并把 `ocr_text` 重置为 `null`。必须重跑时，重跑后需再次回填。

## 5. 输入校验（阶段 3：进入评审前）

```bash
python "<skill>/scripts/validate_input.py" "<evidence_dir>/skill_input.json" --evidence-dir "<evidence_dir>" --strict
```

- 校验 `skill_input.json` 是否符合 `skill.json` 的 `input_schema`，并核对证据包完整性、`review_mode`/`site_code` 与 `manifest.json` 一致、`challenge_page=false`。
- 取证完整性检查：`manifest.screenshots` 为空或列出的截图文件不存在 → error；缺少 `full_page.jpg`、仅有单张视口截图且无 `I*.jpg`、`images/index.json` 存在下载失败 `error` → warning（见 5.1）。
- 返回码 0 才可进入评审；失败按 `[ERROR]` 修复/重采后重试。正式评审前使用 `--strict` 将 warning 升级为 error；若因页面/环境限制确实无法补齐（例如页面禁止全页截图），须在报告中记录例外说明后才能放宽为非严格模式。
- `data_source` 固定 `page_audit`，`review_mode` 沿用 M2。

## 5.1 取证完整性验收标准（R-CAP-01 / R-CAP-02）

- **R-CAP-01 图片下载**：每张商品图/买家秀都必须发起下载；瞬时错误自动重试 4 次（单次 25s 超时 + 线性退避 + Referer/Accept）；仍失败必须在 `images/index.json` 记录 `error`，不得静默跳过。验收目标成功率 100%；残留失败需重试一次，仍失败按“证据缺失”处理并在报告中说明，不得假定图片内容。
- **R-CAP-02 截图证据**：每次采集至少输出首屏 `S01.jpg`；视口滚动无位移必须自动定位内层滚动容器输出 `I01..I14.jpg`；必须始终尝试输出 `full_page.jpg`；`manifest.screenshots` 必须列出全部截图。若 `full_page.jpg` 失败要记录原因；字段值一律以 SSR JSON 为准，截图仅作视觉佐证。
- **验收口径**：`validate_input.py` 默认对完整性告警放行（`errors=0` 即可进入评审），`--strict` 则把 OCR 未回填、图片下载失败、截图不完整全部升级为 error；评审交付前应优先满足 `--strict` 通过，例外须留痕。

## 6. 重跑已有证据包

```bash
python "<skill>/scripts/capture/pipeline.py" --evidence "<evidence_dir>" --mode M2 --skip-images
```

- `--evidence` 相对路径按当前工作目录解析，建议始终传绝对路径。
- 必须传与采集一致的 `--mode`，否则 `review_mode` 会被改写。
- `--skip-images` 仅在 `images/index.json` 已存在时使用；缺失时 `media_list` 本地文件与尺寸信息会缺失。
- 重跑会覆盖 `skill_input.json`（`ocr_text` 重置为 null），需重新回填 OCR 并重跑 `validate_input.py`。

## 7. 只读红线

- 仅允许导航、滚动、点击「展开/See more」类只读控件、截图、下载图片与读取响应；严禁点击加购、下单、提交表单、修改商品或调用写接口。
- 仅使用独立 profile `<workspace>/.workbuddy/collector-profile`，不读写用户日常浏览器数据。
- 直连 HTTP 只返回约 679 字节 PoW 挑战页，不得作为数据源；`manifest.challenge_page=true` 时立即停止并重试人工验证。

## 8. 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| `页面仍处于 PoW 挑战页` | 会话未完成验证或出口区域不可用 | 在已打开 Chrome 窗口完成验证后重跑 `attach` |
| `embedded___MODERN_ROUTER_DATA__.json` 不存在 | 页面未加载成功或站点结构变更 | 检查 `dom.html` 大小与 `manifest.json`；不要基于挑战页继续组装 |
| 截图仍只有 S01 | 页面滚动结构特殊或 `full_page.jpg` 抓取被限制 | 字段仍以 SSR JSON 为准；检查 `shots/full_page.jpg` 是否存在，必要时人工用浏览器全页截图补齐 |
| 图片下载部分失败 | CDN 链接过期或防盗链 | `images/index.json` 会记录 `error`，不中断流程；对照 `json_path` 复查 |
| 回填 OCR 后又跑流水线导致 `ocr_text` 变空 | `build_skill_input.py` 重建 `skill_input.json` | 重新回填 OCR，或不要在回填后重跑 |
