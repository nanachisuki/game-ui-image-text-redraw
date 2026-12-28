<div align="center">

<img src="docs/assets/banner.png" alt="game-ui-image-text-redraw：把旧字擦干净，把中文画得像原生。" width="100%">

# game-ui-image-text-redraw

**把游戏 UI 里烘焙的文字，重绘得像原生一样。**

一个给汉化者的像素级贴图文字重绘工作流 · Agent Skill · DSH Plugin

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?logo=python&logoColor=white)](#环境)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-5B5BD6.svg)](SKILL.md)
[![DSH Plugin](https://img.shields.io/badge/DSH-plugin-4F46E5.svg)](package.json)
[![Tests](https://github.com/nanachisuki/game-ui-image-text-redraw/actions/workflows/tests.yml/badge.svg)](https://github.com/nanachisuki/game-ui-image-text-redraw/actions/workflows/tests.yml)

[为什么不同](#为什么不是又一个去字脚本) · [工作流](#工作流) · [安装](#安装) · [快速开始](#快速开始) · [边界](#边界与诚实) · [English](#english)

</div>

> **一句话**：先分诊文字来源，再按底图分区选去字方法，从原图逐像素量出配色、描边、字号和字距，用超采样重绘中文，最后回读、合成预览、实机复核。适用于 KiriKiri/KAG 的 TLG、XP3，也同样适用于普通 PNG 贴图。

## 为什么不是又一个去字脚本

| 常见做法 | 这个 Skill |
| --- | --- |
| 看见屏幕上的字就擦图 | **先分诊**：贴图、脚本动态绘制、原生菜单，三种情况三种修法 |
| 一个 inpaint 参数走天下 | **按底图分区选方法**：纯色填充 / 无损 donor / 平滑渐变克隆 + 泊松 / 细笔画方向插值 |
| 套一个“差不多”的字号和高对比描边 | **逐像素量**：主色、描边、纯填充 bbox、笔画粗细、中心与左边界 |
| 小字号直接硬画 | **4× 超采样** + LANCZOS，逐字控制字距和描边 |
| “看着还行”就收工 | **可断言验证**：只允许掩膜内变动，未改区域逐字节不变；回读 + 合成预览 + 实机复核 |
| 覆盖原档，翻车重来 | **原档只读**，从带哈希校验的原始备份重跑 |

这些不是更花的技巧，而是为了避开汉化补丁里最常见的返工：**旧字残影、糊块、蓝底白边、字压线，以及改完贴图才发现字是脚本画的。**

## 工作流

```mermaid
flowchart LR
  A["0 · 清点分层"] --> B["1 · 逐像素画像"]
  B --> C{"文字到底在哪？"}
  C -- "烘焙在贴图" --> D["2 · 分区去字"]
  C -- "脚本动态绘制" --> E["改文案 / 字体"]
  C -- "原生控件" --> F["改配置 / 查找键"]
  D --> G["4 · 超采样重绘"]
  G --> H["7 · 回读校验"]
  H --> I["合成预览 → 实机复核"]
```

这不是一条“上传图片、点击生成”的自动化流水线，而是一份交给 AI 代理执行的实战方法论文档（[`SKILL.md`](SKILL.md)）。代理会按项目写小脚本、逐项量取并断言，输出逐条 JSON 报告、清理底版、合成预览与验证结果；两个通用算法 helper 随仓库提供。

## 安装

### 作为 Agent Skill

```bash
git clone https://github.com/nanachisuki/game-ui-image-text-redraw.git \
  ~/.claude/skills/game-ui-image-text-redraw
cd ~/.claude/skills/game-ui-image-text-redraw
python -m pip install -r requirements.txt
```

`~/.claude/skills/` 是 Claude Code 的个人 skills 目录示例；其他支持 Agent Skills 的客户端请放到它自己的 skills 目录，具体路径以对应文档为准。入口始终是 [`SKILL.md`](SKILL.md)，整个目录一起放，代理会按相对路径调用 `scripts/`。

然后在任务里直接点名：

> 用 `game-ui-image-text-redraw` 处理这个设置页的贴图汉化。先分诊，再按流程量取、去字、重绘和验证。

### 作为 DSH 插件

仓库同时声明了 DSH bundle 清单（[`package.json`](package.json) 的 `dsh.bundle`、[`cordis.patch.yml`](cordis.patch.yml) 和 [`index.js`](index.js)）。Host 插件通过 `ctx.skills.registerProvider` 暴露同名 skill，不需要运行时 npm 依赖，也不会往你的用户 skills 目录里复制文件。

在 DSH 的 **插件 → 添加插件** 中填入 `github:nanachisuki/game-ui-image-text-redraw`（或 `https://github.com/nanachisuki/game-ui-image-text-redraw`），或通过支持 CLI 的 profile 安装：

```bash
dsh plugin --profile <profile> add github:nanachisuki/game-ui-image-text-redraw
```

安装后插件列表里会显示「游戏 UI 贴图文字重绘」，会话中可直接点名 `game-ui-image-text-redraw`。如果已按上一节把同一份 skill 放进用户 skills 目录，建议二选一，避免同名副本重复。

### 环境

- Python 3.10+
- `numpy`、`opencv-python`、`Pillow`（见 [`requirements.txt`](requirements.txt)）
- 中文/CJK 字体：Windows 会自动探测常见 Noto/微软雅黑路径，其他系统可给 `find_font(preferred=...)` 显式传字体；找不到时会明确报错
- 梯度域泊松步骤用到 `scipy.sparse` 时，请另行安装 `scipy`
- TLG 编解码、XP3 打包、游戏运行环境：**不在本仓库内**。`SKILL.md` 写清了流程、校验与常见变体，代码需要接你环境里可用的库

## 快速开始

### 1. 细笔画方向去字

```python
from pathlib import Path
import sys

import cv2

sys.path.insert(0, str(Path("scripts").resolve()))
from directional_inpaint import inpaint_directional

bgr = cv2.imread("input.png", cv2.IMREAD_COLOR)       # BGR uint8
mask = cv2.imread("mask.png", cv2.IMREAD_GRAYSCALE) > 0
cleaned = inpaint_directional(bgr, mask)             # 只改 mask 内像素
cv2.imwrite("cleaned.png", cleaned)
```

**别把它当万能橡皮**：mask 要贴住笔画（含抗锯齿），适合跨光带/渐变的细而相干字形；整行标题 bbox、大片密集纹理不要直接交给它。有干净的同位置像素时优先无损 donor；大片平滑渐变优先克隆 + 泊松；复杂纹理找不到干净源就停下换思路。

### 2. 超采样重绘文字层

```python
from pathlib import Path
import sys

from PIL import Image

sys.path.insert(0, str(Path("scripts").resolve()))
from render_layer import find_font, render_layer, composite_center

font_path, font_index = find_font()  # 或显式传 preferred="你的字体.ttc"
layer = render_layer(
    "声音设置", font_path,
    size=18,                              # 以下数值仅作 API 示例
    fill=(255, 255, 255),                 # 必须从原图逐像素量出来
    outline=(0, 73, 134),
    stroke=2.0,
    tracking=1.0,
    font_index=font_index,
    ss=4,                                 # 超采样；特大字可用 2
)

base = Image.open("clean_base.png").convert("RGBA")
px, py = composite_center(base, layer, 160, 48)
print(f"composited at {(px, py)}")
base.save("output.png")
```

两个 helper 是工具箱里的两把刀，不是全部流程：**真正的参数、去字方法、对齐位置、未改区断言，按 [`SKILL.md`](SKILL.md) 对每个项目实测。**

## 仓库内容

| 路径 | 内容 |
| --- | --- |
| [`SKILL.md`](SKILL.md) | Agent Skill 入口：分诊、选法、量取、重绘、编码打包与验证清单 |
| [`package.json`](package.json) | DSH bundle 清单、版本、导出与本地化元数据入口 |
| [`index.js`](index.js) | 零依赖 DSH Host 插件：用 `ctx.skills.registerProvider` 提供同名 skill |
| [`cordis.patch.yml`](cordis.patch.yml) | DSH 插件插入行 |
| [`locale/en.json`](locale/en.json) | DSH 插件英文标题与描述（中文见 [`locale/zh.json`](locale/zh.json)） |
| [`scripts/directional_inpaint.py`](scripts/directional_inpaint.py) | 等照度方向插值去字：适用于细笔画跨连续光带/渐变 |
| [`scripts/render_layer.py`](scripts/render_layer.py) | 超采样逐字排版、描边、字距与 alpha 合成 |
| [`docs/assets/banner.png`](docs/assets/banner.png) | README 头图 / GitHub Social Preview 概念示意 |
| [`docs/assets/icon.png`](docs/assets/icon.png) | DSH 插件图标与市场卡片图标（512×512，透明底） |
| [`docs/assets/make_banner.py`](docs/assets/make_banner.py) | 头图生成脚本 |
| [`docs/assets/make_icon.py`](docs/assets/make_icon.py) | 图标生成脚本 |
| [`docs/launch-kit.md`](docs/launch-kit.md) | 发布文案、GitHub 元数据与传播素材 |
| [`tests/test_helpers.py`](tests/test_helpers.py) | 两个 helper 的烟雾测试（不依赖游戏素材） |
| [`tests/test_plugin.mjs`](tests/test_plugin.mjs) | DSH bundle 清单与插件 provider 契约测试 |
| [`.github/workflows/tests.yml`](.github/workflows/tests.yml) | GitHub Actions 自动测试 |

## 边界与诚实

- **不是所有 UI 字都能靠改图解决**：脚本动态绘制的字改文案/字体，原生菜单改配置/查找键；先分诊再动手。
- **不承诺“全都能无痕”**：未被文字覆盖的装饰、滑槽、圆角、分隔线和未改区域必须逐字节保持；没有合适 donor/纹理源时会明确标记“未重绘/需人工”。
- **合成预览不等于实机验证**：原生主题、焦点框、悬浮态可能不在贴图里；未实机跑过的界面会在交付时写明。
- **不包含游戏素材与 TLG/XP3 实现**：请只处理你有权修改的内容，并保留原始备份。
- **不内置模型权重或云服务**：全部是本地的 Pillow / NumPy / OpenCV 脚本与可读的方法论文档。

## 本地测试

```bash
python -m unittest discover -s tests -v
node --test tests/test_plugin.mjs
```

Python 测试验证 helper 的基本契约（掩膜外不变、返回副本、RGBA 输出、合成不越界）；Node 测试验证 DSH bundle 清单、资源文件与 provider 返回的 skill 目录/正文。它们都不能代替真实素材的 1:1 / 4× 目检和实机复核。

## English

**game-ui-image-text-redraw** is an Agent Skill for localization-grade replacement of text baked into game UI textures.

It triages where text actually comes from, measures palette / outline / size / tracking from pixels, chooses a zone-specific removal method (lossless donor, flat fill, texture-shift clone, Poisson blending, or directional interpolation), redraws with supersampling, and insists on readback and visual verification. It works with plain PNG textures and documents KiriKiri/KAG TLG/XP3 workflows. The repo ships two small reusable helpers and is honest about what cannot be fixed by editing an image.

The repository is also a zero-runtime-dependency DSH bundle. Its Host plugin registers the same skill through `ctx.skills.registerProvider`; install it from DSH with `github:nanachisuki/game-ui-image-text-redraw`.

## License

[MIT](LICENSE) © 2026 nanachisuki

如果这个 Skill 帮你的汉化项目少返工一次，欢迎 Star 和分享。也欢迎带着最小复现样例来提 Issue，让工具箱多覆盖一种真实的底图。
