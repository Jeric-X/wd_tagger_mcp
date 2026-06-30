---
name: sdxl-base-model-prompt-spec
description: SDXL / Animagine 基础模型的 prompt 规范
---

# SDXL 基础模型 Prompt 规范

适用于 `animagine-openpose`、Animagine XL、其他 SDXL anime checkpoint。

SDXL anime 模型适合 Danbooru tag prompt。使用 Danbooru tag、逗号分隔。自然语言可以少量补充，但不要写成长段故事。

## 正向 Prompt 结构

推荐顺序：

```text
[quality] -> [rating/year/meta] -> [subject count] -> [character/appearance] -> [clothing] -> [pose/framing] -> [background/lighting/style]
```

模板：

```text
masterpiece, best quality, very aesthetic, newest, highres,
1girl, solo, full body, looking at viewer,
long hair, blue eyes, white dress,
soft lighting, detailed background
```

质量标签推荐：

```text
masterpiece, best quality, very aesthetic, highres
```

Animagine 常用年代/风格倾向：

```text
newest, recent
```

角色数量：

```text
1girl, 1boy, 2girls, solo
```

构图：

```text
full body, upper body, cowboy shot, portrait, from front, from side, looking at viewer
```

## 负面 Prompt

基础负面模板：

```text
lowres, bad anatomy, bad hands, missing fingers, extra fingers, fewer digits,
cropped, worst quality, low quality, jpeg artifacts, blurry,
watermark, signature, text
```

如果手部问题明显，可加权：

```text
(bad hands:1.2), (extra fingers:1.2), (missing fingers:1.2)
```

不要过度堆负面，否则会降低画面活力。

## 权重写法

ComfyUI 支持：

```text
(blue eyes:1.2), (white dress:1.1)
```

弱化某特征：

```text
(short hair:0.7)
```

建议单个 prompt 里权重不要太多，避免 SDXL 构图变形。

## OpenPose ControlNet 原则

当使用 `animagine-openpose` 时：

- 动作、肢体姿势主要交给 ControlNet。
- prompt 重点描述角色外观、服装、场景、镜头、画风。
- 不要写与参考骨架冲突的动作词。

例如参考图是坐姿，不要写：

```text
running, jumping, standing
```

可以写：

```text
sitting, relaxed pose
```

但若 ControlNet 已经很强，动作词可以少写或不写。

## 同 Pose 批量出图

`animagine-openpose` 适合相同姿势多张抽卡：

- 参考图输入到 `REFERENCE POSE IMAGE`。
- DWPose 生成 pose map。
- batch 中每张图共享同一 pose map，但 seed 不同。
- 修改 `BATCH SIZE` 可一次出多张。

推荐默认：

```text
COMMON WIDTH = 896
COMMON HEIGHT = 1152
BATCH SIZE = 4
ControlNet strength = 0.75 - 1.0
ControlNet end_percent = 0.8
```

如果姿势跟随太弱，提高 strength；如果画面太僵硬或细节受限，降低 strength 或 end_percent。

## 宽高与比例参考

`COMMON WIDTH = 896`、`COMMON HEIGHT = 1152` 只是稳妥默认值，不是固定要求。SDXL/Animagine 可以按目标画面比例选择宽高。

设置原则：

- 宽高优先使用 64 的倍数，至少使用 8 的倍数。
- 按用户想要的最终出图比例设置，不必盲目等于参考图尺寸。
- 使用 OpenPose/ControlNet 时，`COMMON WIDTH` 和 `COMMON HEIGHT` 应同时连接到空 latent 宽高、pose 预处理或 pose 缩放节点。
- 如果参考图是竖图但输出设为横图，pose 可能被拉伸或构图大幅变化；需要保持姿势自然时，输出比例应接近参考图比例。

常用尺寸：

| 用途 | 推荐宽高 | 说明 |
|---|---|---|
| 竖图全身 | `832x1216`, `896x1152`, `1024x1536` | 适合 standing/full body |
| 竖图半身 | `896x1152`, `1024x1280` | 适合 upper body/cowboy shot |
| 方图 | `1024x1024` | 适合头像、半身、构图居中 |
| 横图 | `1152x896`, `1216x832`, `1344x768` | 适合宽背景、多人、横向构图 |

选择建议：

- 用户要“全身竖图”：优先 `896x1152` 或 `832x1216`。
- 用户要“高清大图”且显存足够：可用 `1024x1536` 或 `1536x1024`。
- 用户只说“参考这张图的姿势”：先判断参考图横竖比例，再选择接近比例的目标宽高。
- batch_size 增大时显存占用会近似线性增加；尺寸越大，单批数量应越保守。

## 示例

正向：

```text
masterpiece, best quality, very aesthetic, newest, highres,
1girl, solo, full body, looking at viewer,
long silver hair, blue eyes, hair ornament,
black dress, detached sleeves, thighhighs,
night city, neon lights, cinematic lighting, detailed background
```

负向：

```text
lowres, bad anatomy, bad hands, missing fingers, extra fingers, fewer digits,
cropped, worst quality, low quality, jpeg artifacts, blurry,
watermark, signature, text
```
