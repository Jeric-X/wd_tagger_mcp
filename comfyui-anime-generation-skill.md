---
name: neo_comfyui-anime-generation
description: 使用 ComfyUI 工作流生成二次元风格图片的方法
---

# ComfyUI 二次元生图 Skill

使用 ComfyUI 工作流配合 Danbooru 标签生成二次元风格图片。

## 整体流程

当用户**无参考图**、仅描述需求时：
1. 使用 `comfyui_workflow_list` 查找可用工作流（当前推荐 `anima`）
2. 通过 Danbooru Tag Searcher MCP 工具构建标准化 prompt
3. 执行 `comfyui_workflow_run` 出图
4. 发送 prompt 并标注关键 tag

当用户**基于图片出图**（如「参考这张图，把角色换成XX」「按这个构图跑一张」等）时，采用以下流程：

### 参考图生图流程

**Step A — 标签反推**：使用 wd_tagger 对参考图进行 WD14 反推，获取 Danbooru 标签。具体流程详见 `neo_wd14-tagger-usage` skill。核心流程：`get_session_images` → 下载图片 → 缩放至 512×512 → 通过 MCP JSON-RPC over SSE 调用 `wd14_tag_image_base64`。

**Step B — 视觉理解**：使用 `nkit_ce_vision` 大模型对原图进行深度视觉理解。反推标签无法捕捉的信息（氛围、光影、空间关系、情绪、构图逻辑、风格描述等）由 `nkit_ce_vision` 补充。调用方式：
- `mode="daily"` 用于日常二次元图，获取画面描述、情绪氛围、构图风格
- `mode="professional"` 用于复杂构图或需要精确分析时
- `prompt` 应包含「请详细描述这幅图的画面内容、构图、光影、氛围、角色神态和空间关系」

**Step C — 特征融合**：将 Step A 的反推标签与 Step B 的视觉描述交叉对比，提取以下三类信息：
1. **硬标签（来自 wd_tagger）**：角色、服装、发色、瞳色、姿势等离散标签
2. **软特征（来自 nkit_ce_vision）**：构图、光影方向、情绪氛围、空间层次、风格描述
3. **缺失信息**：标签未覆盖但视觉描述中提到的特征，需手动补充到 prompt

**Step D — 根据用户需求调整**：基于 Step C 的特征分析，结合用户的修改要求（如「角色换成XX」「改成竖版」「去背景」等），修改并生成最终 prompt。除wd_tagger反推的标签已经是标准标签，使用 `search_tags` 确认新增prompt的标准Danbooru标签

**Step E — 选择合适工作流执行**：
工作流列表中可能存在支持图片输入的工作流，优先使用这种工作流，选择好工作流后执行`comfyui_workflow_run`。

**Step F — 输出**：发送生成图片时，附带完整 prompt 和关键修改说明。

## Prompt 构造指导

### Anima 标签顺序（官方强制）

标签必须按以下顺序排列，每个 section 内部可任意排序：

```
[quality/meta/year/safety] → [1girl/1boy/1other] → [character] → [series] → [@artist] → [general tags]
```

| Section | 包含内容 | 示例 |
|---|---|---|
| quality/meta/year/safety | 质量、分辨率、年代、安全分级 | `masterpiece, best quality, year 2025, nsfw` |
| 人数/性别 | 角色数量与性别 | `1girl`, `solo`, `2girls` |
| character | 经确认的 Danbooru 角色标签 | `yoimiya_(genshin_impact)` |
| series | 作品/系列标签 | `genshin_impact` |
| @artist | 画师标签（必须 `@` 前缀） | `@nnn yryr` |
| general tags | 外观、服装、姿势、表情、背景、构图等 | `blonde_hair, smile, white_background` |

### 质量标签

**人工评分类**：`masterpiece`, `best quality`, `good quality`, `normal quality`, `low quality`, `worst quality`

**美学评分类**：`score_9`, `score_8`, `score_7`, `score_6`, `score_5`, `score_4`, `score_3`, `score_2`, `score_1`

可用其中一类、混用或都不用，均可。描绘现有角色时 `score_7` 为上限。

### 年代标签

- 可选，没有要求时不添加
- 具体年份：`year 2025`, `year 2024` ...
- 时期段：`newest` (2022-2023), `recent` (2019-2021), `mid` (2015-2018), `early` (2011-2014), `old` (2005-2010)

### 分辨率/元标签

- 可选，没有要求时不添加
`highres`, `absurdres`, `anime screenshot`, `jpeg artifacts`, `official art` 等

### 安全分级

- 默认nsfw分级，除非有特别的要求
`safe`, `sensitive`, `nsfw`, `explicit`（必须包含其一）

### 画师标签规则

- **必须以 `@` 开头**，不加 `@` 效果极弱
- 格式：`@artist name`
- 一段 prompt 最多 3 个画师标签

### 标签精简（Tag Dropout）

模型训练时随机丢弃标签，**不需要塞入每一个相关标签**——只保留最关键和区分性最强的。

### 数据集标签（风格切换）

在 prompt **最开头另起一行**使用，可大幅改变风格倾向：

- `ye-pop`：LAION-POP 数据集风格，偏抽象/油画/概念艺术。第二行可写 alt-text
- `deviantart`：DeviantArt 数据集风格，偏数字绘画/插画。第二行可写作品标题

示例：
```
ye-pop
Abstract oil painting of three faceless figures

1girl, ...rest of tags...
```

### 适用于 Anima 模型（Hybrid 格式补充）

优先使用 Hybrid 混合格式（标签 + 自然语言双层结构），具体格式要求通过 `get_anima_format` 工具获取完整规范。

### MCP 工具链

| 步骤 | 工具 | 用途 |
|---|---|---|
| 1 | `search_tags` | 搜索角色/作品/属性标准标签 |
| 2 | `get_related_tags` | 获取标签共现关联，补全视觉属性 |
| 3 | `get_anima_format` | 获取 Anima Hybrid 提示词格式规范 |
| 4 | `get_artist_recommendations` | 需要特定画风时推荐画师 |

### MCP 工具使用要求

- **优先使用中文**，中文信息不足时尝试英文
- **搜索顺序**：精确概念 → 关联概念 → 自然语言描述
- 使用 `get_anima_format` 获取 Anima prompt 推荐格式后组装
- 用户要求修改画风等氛围型需求时，尝试搜索画师 tag

### MCP 搜索技巧

- **概念列表用显式分隔符**：空格、中文逗号或顿号分隔，每段 ≤7 字
- **画面描述写自然语句**：完整场景描述不显式分隔
- **查角色/作品时限定 category**：`category="character"` 或 `"copyright"`

## Prompt 输出格式

生成后输出完整 prompt 并标注关键 tag 及用途。
