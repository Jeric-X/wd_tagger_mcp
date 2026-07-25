---
name: anima-base-model-prompt-spec
description: Anima 基础模型的 prompt 规范
---

# Anima 基础模型 Prompt 规范

适用于 `anima`、`anima-control-pose` 等 Anima / Anima Hybrid 架构工作流。

Anima prompt 使用 Anima Hybrid 格式，重视官方标签顺序，可混合 Danbooru tag 与自然语言补充。

## 单个标签格式

除了分数标签如 `score_7`, `score_8`，任何其他任何标签在组成 prompt 时必须将标签内的下换线替换为空格，带括号的tag需要使用`\`转义开闭括号

## 标签顺序

Anima prompt 的标签建议按以下顺序排列，每个 section 内部可灵活排序：

```text
[quality/meta/year/safety] -> [1girl/1boy/1other] -> [character] -> [series] -> [@artist] -> [general tags]
```

| Section | 包含内容 | 示例 |
|---|---|---|
| quality/meta/year/safety | 质量、分辨率、年代、安全分级 | `masterpiece, best quality, year 2025, nsfw` |
| 人数/性别 | 角色数量与性别 | `1girl`, `solo`, `2girls` |
| character | 经确认的 Danbooru 角色标签 | `yoimiya (genshin impact)` |
| series | 作品/系列标签 | `genshin impact` |
| @artist | 画师标签，必须有 `@` 前缀 | `@nnn yryr` |
| general tags | 外观、服装、姿势、表情、背景、构图等 | `blonde hair, smile, white background` |

## 质量与年代标签

质量标签可选：

```text
masterpiece, best quality, good quality, normal quality, low quality, worst quality
score_9, score_8, score_7, score_6, score_5, score_4, score_3, score_2, score_1
```

描绘现有角色时 `score_7` 通常作为上限。

年代标签可选：

```text
year 2025, year 2024
newest, recent, mid, early, old
```

分辨率/元标签可选：

```text
highres, absurdres, anime screenshot, official art
```

安全分级：如用户没有特别要求，可按当前部署策略默认使用 `nsfw`；如需保守输出使用 `safe`。

```text
safe, sensitive, nsfw, explicit
```

## 画师标签

- 画师标签必须以 `@` 开头。
- 格式：`@artist name`
- 一段 prompt 最多 3 个画师标签。
- 用户只描述“某种画风”时，先用 `get_artist_recommendations` 找候选画师，再决定是否加入。

### 推荐的画师

- @liduke
- @nii manabu
- @konya karasue
- @sy4

默认使用 @nii manabu

## Hybrid 格式

Anima 优先使用 Hybrid 混合格式：标签 + 自然语言补充。需要完整规范时调用 `get_anima_format`。

示例：

```text
masterpiece, best quality, newest, nsfw, 1girl, solo, white hair, blue eyes, long hair, elegant dress, standing, sunset, wheat field

In a vast wheat field at golden sunset, she turns back with a gentle smile, warm rim light outlining her figure and hair moving in the wind.
```

## 标签精简

Anima 训练中有 tag dropout，不需要塞入所有相关标签。保留最关键、最有区分度的标签即可。

## 微调模型说明

默认使用harem模型，除非用户指定具体模型或要求尝试不同模型

### miaomiao harem

模型名`miaomiaoHarem_anima12.safetensors`

正面提示词格式推荐：
```
best quality, score_7, score_9, very aesthetic, ultra detailed, fair skin, explicit, high contrast, {此处添加提示词 Add Prompt here}, 
{自然语言提示词}
```

负面提示词推荐：
```
worst quality, low quality, score_1, score_2, score_3, artist name
```

### miaomiao realskin

模型名`miaomiaoRealskin_anima11.safetensors`

正面提示词格式推荐：
```
{此处添加提示词 Add Prompt here},very aesthetic, masterpiece, best quality, ultra-detailed,fair_skin, high contrast,huge filesize,
{自然语言提示词}
```

负面提示词推荐：
```
extra toes,lowres, (bad), text, error, fewer, extra,nostrils, missing, worst quality, jpeg artifacts, low quality, watermark, unfinished, displeasing, oldest, early, signature,artistic error, username, bad feet,scan, high saturation,[abstract], english text, shiny hair,mutated hands,malformed hands,bad feet,
```

### anima base

模型名`waiANIMA_v10Base10.safetensors`

### cat tower

模型名`animaCatTower_v10.safetensors`

## lora

应用lora时应告知用户

### 原神中的茜特拉莉睡衣皮肤

#### lora名称

citlali_(whispers_of_stars_and_smoke)_(genshin_impact).safetensors

#### lora使用说明

- 当用户要求出茜特拉莉的睡衣图片时，自动应用此lora。
- 当用户要求的场景适合睡衣茜特拉莉时，自动应用此lora
- 推荐权重为1

#### 触发词

```
citlali \(whispers of stars and smoke\) \(genshin impact\), 1girl, blue eyes, pink hair, purple hairclip, low twintails, sleep mask, purple dress, white slippers
```

### 绝区零 妄想天使 角色lora

#### lora名称

sunna_aria_nangong_yu_zzz.safetensors

#### lora使用说明

- 只要涉及游戏绝区零中妄想天使组合中的`千夏`、`爱芮`、`南宫羽`任意一个角色，则使用lora
- 推荐cfg为1

#### 南宫羽触发词

```
nangong yu, 1girl, red eyes, black hair, hair ornament, black choker, green halo, white wings, white dress, black gloves, black thighhighs, black high heels
```

#### 千夏触发词

```
sunna \(zenless zone zero\), 1girl, green eyes, green hair, hair ornament, black choker, white shirt, black skirt, pink bag, jewelry, thigh strap, white thighhighs, pink socks, pink shoes
```

#### 爱芮触发词

```
aria \(zenless zone zero\), 1girl, blue eyes, pink hair, headphones, white wings, white dress, pink gloves, pink socks, white shoes
```

### 千夏女仆装(游戏皮肤)

#### lora名称

Sunna-Zenless_anima-base1_v1-1.safetensors

#### 使用说明

- 当要求生成千夏女仆装的图片使用，如果没有提及女仆装不要使用此lora

#### 触发提示词
```
sunna \(afternoon tea break\) \(zenless zone zero\)
```

### ba(blue archive)风格

#### lora名称

ba_style_v2.safetensors

#### lora使用说明

- 当用户要求使用ba(blue archive)风格时使用
- 当用户要求尝试多种风格时使用
- 推荐权重为0.7-1

### 哥伦比娅和桑多涅

哥伦比娅是原神的角色，是愚人众执行官“少女”
桑多涅是原神的角色，是愚人众执行官“木偶”

#### lora名称

columbina+sandrone_1a_anima-000014.safetensors

#### lora使用说明

- 只要涉及游戏原神中`哥伦比娅`、`桑多涅`任意一个角色，使用lora

#### 触发提示词

##### 哥伦比娅 (Columbina)
```
columbina \(genshin impact\), purple eyes, x hair ornament, wing hair ornament, head wings, hair ribbon, white ribbon,
```

哥伦比娅通常是闭眼、带眼罩状态，请根据图片场景去掉`purple eyes`并搭配以下tag使用
```
closed eyes, eye mask,
```

哥伦比娅服装
```
white cape, white dress, layered dress, backless dress, short dress, sleeveless dress, detached collar, white collar, white bowtie, ankle ribbon, wrist ribbon,
```

##### 桑多涅 (Sandrone)

```
sandrone \(genshin impact\), brown hair, single hair bun, medium breasts, low twintails, blue eyes, winding key on back, 
```

桑多涅服装
```
maid headdress, white thighhighs, detached sleeves, white gloves, long sleeves, detached collar, black dress, backless dress, frilled dress, high-low dress, white dress, two-tone dress, layered dress, black collar, back bow, red lining, off-shoulder dress, strapless,
```
