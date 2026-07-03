---
name: comfyui-ai-image-generation
description: 使用 AstrBot、ComfyUI、WD14 反推和 Danbooru 标签生成二次元图片。用于处理文本生图、参考图生图、同姿势批量生成、Anima prompt、SDXL/Animagine prompt、WD14 tagger 调用流程。
---

# ComfyUI 二次元生图 Skill

这是 ComfyUI 二次元生图相关 skill 包的标准入口文件。根据用户请求选择需要读取的专项文档。

## 文档选择

- 在 AstrBot 中处理 AI 生图请求、选择 ComfyUI 工作流、组织参考图流程时，读取 `astrbot-ai-image-generation-flow.md`。
- 需要为 Anima 基础模型编写 prompt 或设置 Anima 相关参数时，读取 `anima-base-model-prompt-spec.md`。
- 需要为 SDXL / Animagine 基础模型编写 prompt、使用 OpenPose ControlNet、设置宽高或 batch 时，读取 `sdxl-base-model-prompt-spec.md`。
- 需要把角色、服装、场景扩写成更有光影、氛围和画面感的 prompt 时，读取 `prompt-composition-tips.md`，再按模型类型读取对应基础模型 prompt 文档。
- 需要对二次元图片做 WD14 反推、提取 Danbooru 标签时，读取 `wd14-tagger-usage.md`。

## 使用原则

1. 先根据用户需求判断任务类型。
2. 只读取与当前任务相关的专项文档。
3. 参考图任务通常先读取 `astrbot-ai-image-generation-flow.md`，再按需读取 `wd14-tagger-usage.md`、`prompt-composition-tips.md` 和对应基础模型 prompt 文档。
4. 输出图片时附上使用的工作流、完整正向 prompt、完整负向 prompt、关键 tag 或修改点。
