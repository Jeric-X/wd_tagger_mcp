---
name: anima-base-model-prompt-spec
description: Anima 基础模型的 prompt 规范
---

# Anima 基础模型 Prompt 规范

适用于 `anima`、`anima-control-pose` 等 Anima / Anima Hybrid 架构工作流。

Anima prompt 使用 Anima Hybrid 格式，重视官方标签顺序，可混合 Danbooru tag 与自然语言补充。

## 标签顺序

Anima prompt 的标签建议按以下顺序排列，每个 section 内部可灵活排序：

```text
[quality/meta/year/safety] -> [1girl/1boy/1other] -> [character] -> [series] -> [@artist] -> [general tags]
```

| Section | 包含内容 | 示例 |
|---|---|---|
| quality/meta/year/safety | 质量、分辨率、年代、安全分级 | `masterpiece, best quality, year 2025, nsfw` |
| 人数/性别 | 角色数量与性别 | `1girl`, `solo`, `2girls` |
| character | 经确认的 Danbooru 角色标签 | `yoimiya_(genshin_impact)` |
| series | 作品/系列标签 | `genshin_impact` |
| @artist | 画师标签，必须有 `@` 前缀 | `@nnn yryr` |
| general tags | 外观、服装、姿势、表情、背景、构图等 | `blonde_hair, smile, white_background` |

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

## Hybrid 格式

Anima 优先使用 Hybrid 混合格式：标签 + 自然语言补充。需要完整规范时调用 `get_anima_format`。

示例：

```text
masterpiece, best quality, newest, nsfw, 1girl, solo, white hair, blue eyes, long hair, elegant dress, standing, sunset, wheat field

In a vast wheat field at golden sunset, she turns back with a gentle smile, warm rim light outlining her figure and hair moving in the wind.
```

## 标签精简

Anima 训练中有 tag dropout，不需要塞入所有相关标签。保留最关键、最有区分度的标签即可。
