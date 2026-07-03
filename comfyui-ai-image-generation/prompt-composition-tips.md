---
name: prompt-composition-tips
description: 二次元生图 prompt 的通用构图、光影、氛围和标签组织经验
---

# Prompt 构图与氛围经验

适用于 Anima、SDXL / Animagine 等二次元生图工作流。模型专属标签顺序仍以对应基础模型 prompt 规范为准。

## 使用时机

- 用户只给了主题、角色、服装或场景，需要补成完整画面。
- 用户要求“更有氛围”“更好看”“更有画面感”“不要只堆 tag”。
- 已经通过 `search_tags` 标准化关键 Danbooru 标签，需要组织最终 prompt。

## 只补充现有规范未覆盖的信息

现有规范已经覆盖：

- Anima / SDXL 的标签顺序。
- Anima Hybrid 的标签 + 自然语言格式。
- Danbooru 标签工具链和 `search_tags` 标准化流程。

本文件只补充 prompt 的画面组织经验：光影、色彩、环境互动和情绪收束。

## 标签与段落分层

优先把 prompt 分成两层：

```text
[已确认的 Danbooru 标签：质量、安全、角色、角色特征、服饰、场景、光线]

[自然语言段落：角色在场景中的具体动作、光线如何落到角色身上、环境如何影响角色、画面氛围]

[可选的短句收尾：整体风格和情绪]
```

标签层负责“有什么”，例如角色、服饰、颜色、场景元素、姿势、构图。

自然语言段落负责“什么样”，例如光线方向、空气感、角色与环境的关系、情绪和镜头感。

风格词不要默认当作 Danbooru 标准标签。写入标签层前必须用 `search_tags` 确认；查不到或不确定时，放到自然语言段落里作为描述词。

SDXL / Animagine 不要写成长故事，自然语言保持简短；Anima 可以更积极使用 Hybrid 格式。

## 先定光，再定色

构建场景时先决定光线，再决定色彩基调：

- 光源位置：逆光、侧逆光、顶光、窗光、月光。
- 色温：日落暖光、月夜冷蓝、清晨薄雾、室内暖灯。
- 软硬：`soft_lighting`、`hard_lighting`、`volumetric_lighting`、`dappled_light`。

光线确定后，再选择色彩或风格方向。相关词写入标签层前必须先用 `search_tags` 确认；未确认时写成自然语言描述。

## 让环境影响角色

不要只写背景存在，要写环境和角色产生物理或视觉互动：

- 风影响头发和衣物：`wind`、`hair_blowing_in_wind`。
- 水影响皮肤、衣物或翅膀：`water_drops`、`wet_clothes`。
- 花瓣、雪、雾、光斑进入角色周围空间：`petals`、`snow`、`mist`、`fog`、`dappled_light`。
- 光线落在头发、脸、肩膀、翅膀或衣褶上。

这种互动通常比单纯增加背景名词更能提升画面感。

## 场景与氛围补充维度

场景 prompt 不只描述地点，还要描述时间、光线、空气、材质、角色与环境的互动，以及画面停在哪一瞬间。

### 构图层

- 镜头距离：近景、半身、七分身、全身、远景。
- 镜头角度：俯视、仰视、侧面、三分之四视角、倾斜镜头。
- 前中后景：前景可放花瓣、窗框、树影、雨滴；中景放角色；远景放天空、建筑、海平线。
- 留白与视线方向：角色看向画面外时，给视线方向留出空间，让画面更有呼吸感。

可先用自然语言确定构图，再把能查到的部分用 `search_tags` 转成标准标签。

### 时间与天气

- 时间比地点更能带氛围：清晨、黄金时刻、蓝调时刻、午夜、雨夜。
- 天气可以决定情绪：细雨、雨后、雪中、雪停后、潮湿空气、夏日热浪。
- 状态比单词更有画面：不要只写“下雨”，可以写雨刚停、地面反光、发梢还带水。

### 材质与触感

- 服装材质：丝绸、缎面、蕾丝、薄纱、湿衣、皮革、金属饰品。
- 场景材质：湿润路面、抛光地板、旧木头、磨砂玻璃、石阶、水面。
- 材质要接光：缎面反射暖光，湿润路面反射霓虹，金属饰品出现高光。

### 空间气氛

- 空气介质：薄雾、蒸汽、尘埃、海雾、雨丝、雪粒。
- 光穿过介质：窗帘缝隙的阳光、雾中的月光、舞台光里的尘埃。
- 空间层次：前景遮挡、中景人物、远景光源或建筑，可以让普通背景变得更立体。

### 情绪姿态

- 不只写表情，也写身体状态：放松肩膀、微微歪头、伸手、停住脚步、回头。
- 情绪要和环境一致：安静、怀旧、节日感、孤独感、仪式感、亲密感。
- 避免只写 `smile`，可以用自然语言描述温柔微笑、淡淡笑意、若有所思的表情。

### 动态瞬间

- 抓住“刚刚发生”或“即将发生”的一帧：风刚吹起头发、花瓣停在半空、手指刚碰到水面。
- 动态不一定是大动作，衣摆、发丝、水波、光斑的轻微变化也能让画面更自然。

### 色彩关系

- 主色 + 点缀色：冷蓝月光里有一盏暖色灯笼。
- 角色和背景对比：白裙在深色森林中、红伞在灰雨街道中。
- 不要只堆颜色词，要说明颜色之间的关系和视觉重点。

## 用一句短句收束氛围

自然语言段落末尾可加一句短的风格/情绪收束，避免模型自由发散：

```text
Painterly, romantic, peaceful.
Fresh, clean, summer poolside aesthetic.
Golden, breezy, cliffside sunset portrait.
Ethereal, quiet, misty lake morning portrait.
```

收尾短句应与用户目标一致，不要每次都套用同一种风格。

## 常用风格方向

下表中的词是候选 prompt 词，不保证都是 Danbooru 标准标签。使用前先用 `search_tags` 查标准写法；查不到时保留在自然语言段落中。

| 方向 | 候选词 | 适合场景 |
|---|---|---|
| 水彩空气感 | `watercolor_effect`, `haze`, `soft_focus` | 日落、晨雾、海边 |
| 厚涂暖色调 | `painterly`, `warm_colored`, `dappled_light` | 花田、森林、黄昏 |
| 清爽干净 | `cel_shading`, `flat_color`, `bright_daylight` | 泳池、沙滩、夏日 |
| 冷色静谧 | `cool_colored`, `moonlight`, `glowing` | 月夜、星空、冰洞 |
| 梦幻唯美 | `pastel`, `haze`, `soft_lighting` | 樱花、花海、晨雾 |
| 电影感 | `cinematic lighting`, `film grain`, `depth of field`, `rim light` | 黄昏、雨夜、城市、战斗前夕、孤独氛围 |
| 日系清透插画 | `bright daylight`, `clear sky`, `soft lighting`, `light particles` | 校园、夏天、海边、窗边、制服 |
| 厚涂幻想 | `painterly`, `brush strokes`, `volumetric lighting`, `detailed background` | 森林、遗迹、花田、魔法、神圣感角色 |
| 赛璐璐动画感 | `cel shading`, `anime screenshot`, `flat color`, `clean lines` | 角色立绘、动作姿势、表情、清晰人物 |
| 霓虹夜景 | `neon lights`, `night city`, `wet pavement`, `glowing`, `colorful reflections` | 都市、雨夜、街头、未来感 |
| 哥特暗调 | `gothic`, `dark background`, `candlelight`, `lace`, `dramatic shadows` | 教堂、古堡、黑裙、吸血鬼感 |
| 洛可可华丽礼服 | `rococo`, `ornate dress`, `frills`, `lace`, `gold trim`, `chandelier` | 公主、舞会、宫殿、偶像礼服 |
| 和风静谧 | `kimono`, `torii`, `tatami`, `paper lantern`, `cherry blossoms`, `moonlight` | 神社、庭院、樱花、月夜 |
| 蒸汽朋克 | `steampunk`, `gears`, `brass`, `goggles`, `clockwork`, `smoke` | 机械少女、工坊、飞艇、复古幻想 |
| 童话绘本 | `storybook illustration`, `whimsical`, `soft colors`, `cozy lighting`, `magical forest` | 小屋、森林、魔女、精灵、温暖奇幻 |
| 冷淡高级感 | `minimalist`, `muted colors`, `cool colored`, `soft shadows`, `simple background` | 现代服装、白背景、杂志感头像 |

使用风格方向时，先确定画面逻辑：

- 电影感：强光源、明暗对比、景深和边缘光。
- 日系清透插画：低对比、干净色块、明亮空气。
- 厚涂幻想：材质和光影优先，背景有叙事感。
- 赛璐璐动画感：轮廓明确、颜色干净、阴影块状。
- 霓虹夜景：冷暗环境、高饱和点光源、地面或玻璃反射。
- 哥特暗调：深色主体、烛光或窗光、精细服饰材质。
- 洛可可华丽礼服：复杂服装、室内装饰、金色暖光点缀。
- 和风静谧：留白、自然元素、传统建筑或器物。
- 蒸汽朋克：铜色金属、机械细节、蒸汽空气感。
- 童话绘本：可爱的形状、柔和色彩、温暖奇幻物件。
- 冷淡高级感：少元素、低饱和、姿态和材质撑画面。

## 避免照搬

- 不要全盘照抄示例 prompt，要按用户需求选择性使用。
- 不要凭记忆硬写角色标签，角色、作品、姿势和关键属性仍应先用 `search_tags` 查标准标签。
- 不要把未经确认的风格词当作 Danbooru 标签；查不到时写成自然语言描述。
- 不要把自然语言写成复杂剧情；重点描述画面中能看见的内容。
- 不要忘记角色标志性特征，但只补对识别有帮助的关键特征。
