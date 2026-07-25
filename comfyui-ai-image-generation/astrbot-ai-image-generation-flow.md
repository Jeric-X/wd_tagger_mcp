---
name: astrbot-ai-image-generation-flow
description: 在 AstrBot 中处理 AI 生图请求并调用 ComfyUI 工作流的方法
---

# AstrBot AI 生图流程

用于在 AstrBot 对话中处理 AI 生图请求，选择合适的 ComfyUI 工作流，并根据模型架构调用对应 prompt 规范。

相关 prompt 规范：

- Anima 基础模型：见 `anima-base-model-prompt-spec.md`
- SDXL / Animagine 基础模型：见 `sdxl-base-model-prompt-spec.md`

## 工作流选择

优先通过 `comfyui_workflow_list` 查询可用工作流，再根据用户需求选择。

| 需求 | 推荐工作流 | 说明 |
|---|---|---|
| 无参考图，Anima 二次元出图 | `anima` | 适合 Anima 风格文本生成 |
| 参考姿势，Anima 架构 | `anima-control-pose` | Anima 实验性 pose adapter |
| 参考姿势，成熟同 pose 批量出图 | `animagine-openpose` | SDXL/Animagine + OpenPose ControlNet，优先推荐 |

## 仅文本出图

1. 使用 `comfyui_workflow_list` 列出工作流列表和描述，依据用户需求选择合适的工作流。
2. 判断工作流使用 Anima 还是 SDXL。
3. 按模型类型套用 prompt 和模型参数规范：
   - Anima：`anima-base-model-prompt-spec.md`
   - SDXL / Animagine：`sdxl-base-model-prompt-spec.md`
3. 执行 `comfyui_workflow_run`，成功后系统会自动发送图片，无须监控状态。多次出图可以直接再次执行，系统会自动排队。
4. 回复完整的 prompt、关键 tag 说明，如果是英文同时翻译成中文。

## 基于参考图出图

当用户说“参考这张图”“按这个姿势”“按这个构图”“把角色换成 XX”时，按以下流程。

### Step A - 标签反推

使用 wd_tagger 工具对参考图进行 WD14 反推，获取 Danbooru 标签。具体流程见 `neo_wd14-tagger-usage` skill：

### Step B - 视觉理解

使用 `nkit_ce_vision` 补充反推标签无法捕捉的信息：氛围、光影、空间关系、情绪、构图逻辑、风格描述。

- `mode="daily"`：日常二次元图，获取画面描述、情绪氛围、构图风格。
- `mode="professional"`：复杂构图或需要精确分析时。
- prompt 建议包含：“请详细描述这幅图的画面内容、构图、光影、氛围、角色神态和空间关系”。

### Step C - 特征融合

从 Step A 和 Step B 中提取：

1. **硬标签**：角色、服装、发色、瞳色、姿势等离散 Danbooru 标签。
2. **软特征**：构图、光影方向、情绪氛围、空间层次、风格描述。
3. **缺失信息**：标签未覆盖但视觉描述中提到的关键特征。

### Step D - 根据用户需求调整

结合用户要求修改 prompt，例如角色替换、换服装、改背景、改画风、改横竖图

### Step E - 标签标准化

将重整后的输入使用`search_tags`工具转化为标准标签，具体要求参照对应基础模型的规范skill

### Step F - 选择工作流执行

- 需要相同姿势：优先 `animagine-openpose`。
- 需要 Anima 风格且用户接受实验性 pose 控制：使用 `anima-control-pose`
- 或者其他适合或用户指定的工作流

### Step G - 输出

回复生成图片，并附完整 prompt、负面 prompt、关键修改点、使用的工作流。

## Danbooru Tag 工具链

| 步骤 | 工具 | 用途 |
|---|---|---|
| 1 | `search_tags` | 搜索角色、作品、属性标准 Danbooru tag 标签 |
| 2 | `get_related_tags` | 获取标签共现关联，补全视觉属性 |
| 3 | `get_anima_format` | 获取 Anima Hybrid 提示词格式规范 |
| 4 | `get_artist_recommendations` | 需要特定画风时推荐画师 |

工具使用要求：

- 优先使用中文搜索；中文不足时尝试英文。
- 搜索顺序：精确概念 -> 关联概念 -> 自然语言描述。
- 查角色/作品时限定 category：`category="character"` 或 `category="copyright"`。
- SDXL/Animagine 也应尽量使用标准 Danbooru tag，但不需要 Anima 的 `@artist` 格式。

搜索技巧：

- 概念列表用空格、中文逗号或顿号分隔，每段不超过 7 字。
- 画面描述可写自然语句。
