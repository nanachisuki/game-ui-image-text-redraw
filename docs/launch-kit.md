# Launch kit · 发布与传播素材

> 这是维护者用的发布素材，不是使用说明。
>
> `docs/assets/banner.png` 是概念示意图，**不是真实游戏截图**。发布时别把它标成“实机对比”；没有实机跑过的案例，就用“合成预览”或“示意”如实标注。不作“100% 无痕”“支持所有游戏”之类的承诺。

仓库：[github.com/nanachisuki/game-ui-image-text-redraw](https://github.com/nanachisuki/game-ui-image-text-redraw)

## 1. 定位

**一句话（中文）**

> 把游戏 UI 里烘焙的文字，重绘得像原生一样。

**一句话（English）**

> An Agent Skill for localization-grade redraw of text baked into game UI textures.

**三个卖点**

1. **先分诊，再动手**：区分贴图、脚本动态绘制和原生菜单，少做无用功。
2. **按底图选去字法**：无损 donor、纯色填充、纹理平移克隆、克隆 + 泊松、等照度方向插值，而不是一个蒙版走天下。
3. **量完再画，还能验证**：逐像素量色 / 描边 / 字号 / 字距，超采样重绘，未改区逐字节断言 + 回读 + 合成预览 + 实机复核。

**不要这样宣传**

- “一键全自动汉化所有游戏”
- “AI 智能去字，100% 无痕”
- 把概念示意图 / 合成预览说成实机截图
- 承诺支持某个具体游戏的某个版本（除非附上了可复现证据）

## 2. GitHub 仓库元数据

**About description**

```text
Agent Skill for pixel-accurate text replacement in game UI textures: triage, measure, inpaint, supersampled redraw, verify. 汉化游戏界面烘焙文字的重绘工作流。
```

**Topics**

```text
agent-skills
ai-agents
chinese-localization
deepseek-harness
dsh-plugin
game-localization
game-ui
image-inpainting
image-processing
kirikiri
opencv
pillow
tlg
visual-novel
xp3
```

**首版 Release 标题**

```text
v1.0.0 — 把旧字擦干净，把中文画得像原生
```

**首版 Release 摘要**

> 首个公开版本：一套先分诊、按底图分区去字、逐像素量取、超采样重绘并强制回读校验的游戏 UI 贴图汉化工作流。附带方向插值与超采样文字层两个 helper、烟雾测试和 GitHub Actions。

## 3. 首发帖

### 中文 · 通用版（微博 / 即刻 / 社区动态）

我把做游戏 UI 汉化时最烦的一类活，整理成了一个开源 Agent Skill：**game-ui-image-text-redraw**。

它不管翻译，也不假装一张蒙版能修所有图。它只做一件事：**把烘焙在贴图里的旧字弄干净，再按原图的配色、描边、字号和字距把中文画回去**。

流程很“轴”：

1. 先分诊——字在贴图、脚本，还是原生菜单？
2. 逐像素量主色、描边、纯填充 bbox
3. 按底图分区选去字法：无损 donor / 纯色填充 / 平移克隆 / 克隆 + 泊松 / 细笔画方向插值
4. 4× 超采样重绘，逐字控制字距
5. 只准动掩膜，未改区逐字节断言；回读、合成预览、实机复核
6. 没有干净源就停手，不编造“无痕”

MIT 开源，本地 Pillow / NumPy / OpenCV 就能跑；TLG / XP3 的编码与打包步骤也写在里面了（编解码库需自备）。

Repo：https://github.com/nanachisuki/game-ui-image-text-redraw

如果你也在做汉化或游戏 UI，欢迎试试、拍砖，或者带着一种新的底图类型来提 Issue。

#游戏汉化 #开源 #AgentSkill #AI代理

### 中文 · 技术社区长文（V2EX / 知乎 / 少数派）

**标题：不是所有 UI 文字都能改图：我把“游戏贴图汉化”写成了一套可断言的工作流**

做汉化时最怕的不是翻译，而是设置页里那一排烘焙在 PNG / TLG 里的字。文本早就在脚本里，字却画在图上；擦不干净一眼假，拿大蒙版硬盖又像补丁。

我把自己踩过的坑整理成了一个 Agent Skill，刚开源：

**https://github.com/nanachisuki/game-ui-image-text-redraw**

它首先要求“先分诊”：字真的在贴图里吗？还是在脚本里的 `drawText`？还是原生菜单？三种情况三种修法，改错对象会白干。

如果确实在贴图里，也没有万能 inpaint：

- 同位置有干净像素：无损 donor 精确复制
- 纯色 / 扁条按钮：量好颜色和边框后平整填充
- 有丰富纹理：在同图找干净源块平移克隆
- 大片平滑渐变上的大标题：整块克隆 + 梯度域泊松融合
- 细而相干的笔画跨光带 / 斜纹：才轮到等照度方向插值
- 都不行、找不到干净源：标记人工或“未重绘”，别糊一块上去

重绘前从原图量主色、描边、字号、字距和纯填充 bbox，再做 4× 超采样和 alpha 合成。每张图都要求输出逐条 JSON；未改区域必须逐字节不变；最后回读、合成预览，能实机就跑实机。合成图只是静态近似，不会冒充实机截图。

仓库里有两个随手可用的 Python helper（方向插值、超采样文字层）和测试，但主线是 `SKILL.md` 的方法论。MIT 协议，欢迎 Issue / PR 补充更多底图类型和失败案例。

**发帖配图建议**：README 头图；再用 1–2 张自己有权公开的最小合成示例，并明确标注“合成预览 ≠ 实机”。不建议用未授权的游戏截图或素材。

### 小红书 / 图文短版

**标题：游戏汉化最烦的“图里的字”，我做成了一套工作流**

做汉化的人应该都懂：文本都在，字却印在贴图里😭

我整理了一个开源 Agent Skill，专门处理这种烘焙文字的替换：

✅ 先分诊：贴图 / 脚本 / 原生菜单
✅ 不迷信 inpaint：按底图分区选方法
✅ 量色、描边、字号、字距，再 4× 超采样重绘
✅ 未改区逐字节断言，回读 + 合成预览 + 实机复核
✅ 找不到干净源会停手，不乱糊

📦 MIT 开源
🔗 GitHub：nanachisuki/game-ui-image-text-redraw

#游戏汉化 #汉化 #GitHub开源 #AI工具 #AgentSkill #游戏UI #独立游戏

> 配图请标“概念示意图 / 合成预览”。如自己录屏，先说明是示例素材。

### English · X / Mastodon

```text
Built an Agent Skill for a stubborn localization problem: text baked into game UI textures.

Triage → measure → zone-specific erase → supersampled redraw → readback + visual verify.

No magic inpaint. It knows when to stop.

https://github.com/nanachisuki/game-ui-image-text-redraw
```

### English · short forum post

> **Redrawing text baked into game UI textures — an Agent Skill**
>
> I published `game-ui-image-text-redraw`, a workflow for localization teams that have to replace baked-in UI labels, buttons and tiny stateful textures without leaving ghost strokes or blurry patches.
>
> The skill starts with source triage (texture vs. script-drawn vs. native control), then picks a removal method per zone: lossless donor, flat fill, shifted-texture clone, gradient-domain Poisson, or directional isophote interpolation for thin glyphs. New text is measured from the original pixels and redrawn with supersampling. The workflow insists on byte-for-byte assertions outside the allowed mask, readback, composite previews and honest in-game verification.
>
> It ships two small Python helpers (directional inpainting and supersampled text compositing), smoke tests and GitHub Actions — plus a candid list of when to stop.
>
> MIT. Feedback and new failure cases welcome: https://github.com/nanachisuki/game-ui-image-text-redraw

## 4. 30 秒演示脚本

没有实机录屏时，先讲“这是流程 + 概念示意”，不要演成“一键出图”。

| 秒数 | 画面 | 旁白 / 字幕 |
| --- | --- | --- |
| 0–5 | README 头图，高亮“旧字擦干净 → 中文像原生” | 游戏 UI 文字烘焙在贴图里，汉化只能改图。 |
| 5–12 | 展示 `SKILL.md` 的分诊表 | 第一步不是去字，是先确认：在贴图、脚本，还是原生控件里。 |
| 12–20 | 展示分区去字方法表 + 方向插值代码 | 不同底图不同刀法：donor、纯色、克隆、泊松、方向插值；没有万能 inpaint。 |
| 20–26 | 展示 `render_layer.py` 调用和一张“合成预览”示意 | 配色、描边、字号、字距从原图量，4× 超采样重绘。 |
| 26–30 | 仓库地址 + `MIT` + 测试徽章 | 先分诊、再量、后画、回读校验。开源地址在简介。 |

## 5. 视觉规范

- **气质**：工程笔记 + 冷色夜光；可靠、克制，不“魔法 AI”。
- **主色**：深海军蓝 `#06142B` → `#143471`，青蓝高光 `#5DE4F7`，正文白 `#F7FBFF`。
- **强调**：暖橙只做极小面积点缀；不要大面积金色。
- **字体**：思源黑体 / Noto Sans SC（标题 Bold）；等宽英文用 Consolas 或 DejaVu Sans Mono。
- **头图 / Social Preview**：`docs/assets/banner.png`，1280 × 640，PNG，小于 1 MB；重生成：`python docs/assets/make_banner.py`。
- **措辞**：多讲“测量、选择、断言、停手”，少用“智能、全自动、无痕神器”。

## 6. 发布检查清单

- [ ] GitHub About 填好一句话，Topics 已加
- [ ] Social preview 上传 `docs/assets/banner.png`
- [ ] README 的 Actions 徽章为绿色（或暂时隐藏）
- [ ] Release `v1.0.0` 已发布
- [ ] 没有把合成预览 / 概念图标成实机截图
- [ ] 素材拥有修改与公开权限，仓库没有私密路径、密钥或未授权游戏资源
- [ ] 帖子中的链接可打开，手机端 README 正常渲染
