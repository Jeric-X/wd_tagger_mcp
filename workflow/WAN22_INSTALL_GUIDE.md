# Wan2.2 ComfyUI 本地安装指南

这份指南用于在 RTX 5080 16GB 显卡上，用 ComfyUI 本地运行 Wan2.2 视频生成工作流。

你的 ComfyUI 地址：

```text
http://pc.jericx.xyz:48000/
```

推荐路线：

```text
先跑通 Wan2.2 TI2V 5B -> 再尝试 14B fp8/GGUF -> 最后再研究 WanVideoWrapper 高级工作流
```

## 1. 先准备什么

第一阶段目标：

```text
Wan2.2 TI2V 5B
```

先用 5B 是因为它最适合 RTX 5080 16GB：能做文生视频，也能做图生视频，比 14B 更容易跑通，排错成本低。

一开始不要直接上：

```text
Wan2.2 14B fp16
WanVideoWrapper 高级工作流
MultiTalk / WanAnimate / FantasyTalking
```

这些后面都有用，但会引入更多模型、更多自定义节点，也更容易遇到版本和显存问题。

## 2. 下载链接总览

这一节是下载入口汇总。建议按“现在下载”和“后面再下载”分批处理。

Wan2.2 ComfyUI 官方教程：

```text
https://docs.comfy.org/tutorials/video/wan/wan2_2
```

ComfyUI 官方下载：

```text
https://www.comfy.org/download
```

ComfyUI 官方更新教程：

```text
https://docs.comfy.org/installation/update_comfyui
```

### 现在下载：Wan2.2 TI2V 5B

第一轮只需要下载这 3 个模型文件。

Diffusion 模型：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors
```

文本编码器：

```text
https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
```

VAE：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/vae/wan2.2_vae.safetensors
```

官方 5B 工作流 JSON，可选。ComfyUI 模板浏览器里通常也能直接加载：

```text
https://raw.githubusercontent.com/Comfy-Org/workflow_templates/refs/heads/main/templates/video_wan2_2_5B_ti2v.json
```

### 后面再下载：Wan2.2 14B T2V 官方 fp8

等 5B 跑通以后再下载这些。

14B T2V high-noise 模型：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors
```

14B T2V low-noise 模型：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors
```

14B T2V VAE：

```text
https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors
```

14B T2V 使用和 5B 相同的文本编码器：

```text
https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
```

官方 14B T2V 工作流 JSON：

```text
https://raw.githubusercontent.com/Comfy-Org/workflow_templates/refs/heads/main/templates/video_wan2_2_14B_t2v.json
```

### 后面再下载：Wan2.2 14B I2V 官方 fp16

注意：这套对 RTX 5080 16GB 比较重。如果显存吃紧，后续优先考虑 GGUF 或 wrapper 工作流。

14B I2V high-noise 模型：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp16.safetensors
```

14B I2V low-noise 模型：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp16.safetensors
```

14B I2V VAE：

```text
https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors
```

14B I2V 使用和 5B 相同的文本编码器：

```text
https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
```

官方 14B I2V 工作流 JSON：

```text
https://raw.githubusercontent.com/Comfy-Org/workflow_templates/refs/heads/main/templates/video_wan2_2_14B_i2v.json
```

### 可选：14B GGUF 量化模型

GGUF 适合 16GB 显存，因为它能降低显存压力。

Wan2.2 T2V A14B GGUF：

```text
https://huggingface.co/bullerwins/Wan2.2-T2V-A14B-GGUF
```

Wan2.2 I2V A14B GGUF：

```text
https://huggingface.co/bullerwins/Wan2.2-I2V-A14B-GGUF
```

QuantStack Wan2.2 GGUF 合集：

```text
https://huggingface.co/QuantStack/Wan2.2_GGUF
```

ComfyUI-GGUF 自定义节点：

```text
https://github.com/city96/ComfyUI-GGUF
```

安装位置：

```text
ComfyUI/custom_nodes/ComfyUI-GGUF
```

在 ComfyUI 根目录下通常这样安装：

```text
cd custom_nodes
git clone https://github.com/city96/ComfyUI-GGUF.git
```

安装后重启 ComfyUI。

### 可选：WanVideoWrapper 高级节点

后面如果你想玩 GGUF 实验、WanAnimate、FantasyTalking、MultiTalk、VACE 等高级 Wan 工作流，再安装这个。

WanVideoWrapper：

```text
https://github.com/kijai/ComfyUI-WanVideoWrapper
```

Kijai Wan2.2 fp8 scaled 模型：

```text
https://hf-mirror.com/Kijai/WanVideo_comfy_fp8_scaled
```

安装位置：

```text
ComfyUI/custom_nodes/ComfyUI-WanVideoWrapper
```

在 ComfyUI 根目录下通常这样安装：

```text
cd custom_nodes
git clone https://github.com/kijai/ComfyUI-WanVideoWrapper.git
```

安装后需要查看该仓库 README 里的当前依赖安装命令。这个 wrapper 更新很快，不建议照旧教程猜依赖版本。

### 可选：对口型和视频配音

这些不是第一次跑 Wan2.2 必需的内容。

MuseTalk：

```text
https://github.com/TMElyralab/MuseTalk
```

LatentSync：

```text
https://github.com/bytedance/LatentSync
```

MMAudio 视频生成声音：

```text
https://github.com/hkchengrex/MMAudio
```

FoleyCrafter：

```text
https://github.com/open-mmlab/FoleyCrafter
```

## 3. 检查 ComfyUI 版本

打开：

```text
http://pc.jericx.xyz:48000/
```

在 ComfyUI 菜单里检查是否存在这个模板：

```text
Workflow -> Browse Templates -> Video -> Wan2.2 5B video generation
```

如果存在，继续下一步。

如果不存在，先更新 ComfyUI。Wan2.2 官方工作流需要较新的 ComfyUI。

ComfyUI 版本偏旧的常见表现：

```text
找不到 Wan2.2 模板
Wan2.2 节点显示红色 / unknown
模型加载节点看不到对应模型类型
视频 latent 相关节点缺失
```

## 4. 找到真正的 ComfyUI 根目录

你需要找到 ComfyUI 的实际安装目录。它通常包含这些文件和文件夹：

```text
ComfyUI/
  main.py
  models/
  custom_nodes/
  input/
  output/
```

注意：这份指南文件位于：

```text
E:\projects\comfy
```

这里不一定是你的 ComfyUI 本体目录。模型文件要放到真正的 ComfyUI `models` 目录里，而不是随便放在这个笔记项目里。

## 5. 创建或检查模型文件夹

在真正的 ComfyUI 根目录下，确认这些文件夹存在：

```text
ComfyUI/
  models/
    diffusion_models/
    text_encoders/
    vae/
```

如果缺少文件夹，就手动新建。

## 6. 下载 5B 模型文件

第一轮只下载这 3 个：

```text
wan2.2_ti2v_5B_fp16.safetensors
umt5_xxl_fp8_e4m3fn_scaled.safetensors
wan2.2_vae.safetensors
```

放置方式如下：

```text
ComfyUI/
  models/
    diffusion_models/
      wan2.2_ti2v_5B_fp16.safetensors

    text_encoders/
      umt5_xxl_fp8_e4m3fn_scaled.safetensors

    vae/
      wan2.2_vae.safetensors
```

下载直链在第 2 节“现在下载：Wan2.2 TI2V 5B”里。

官方教程：

```text
https://docs.comfy.org/tutorials/video/wan/wan2_2
```

## 7. 重启 ComfyUI

模型文件放好后，重启 ComfyUI。

然后重新打开：

```text
http://pc.jericx.xyz:48000/
```

这样 ComfyUI 才会重新扫描模型目录。

## 8. 加载官方 5B 工作流

在 ComfyUI 里打开：

```text
Workflow -> Browse Templates -> Video -> Wan2.2 5B video generation
```

加载工作流后，检查这些节点：

```text
Load Diffusion Model
  model: wan2.2_ti2v_5B_fp16.safetensors

Load CLIP / Text Encoder
  model: umt5_xxl_fp8_e4m3fn_scaled.safetensors

Load VAE
  model: wan2.2_vae.safetensors
```

如果下拉框里看不到模型：

```text
1. 检查文件是否放在正确目录。
2. 检查文件名是否被改过。
3. 重启 ComfyUI。
4. 刷新浏览器页面。
```

## 9. 第一次文生视频测试

第一次用保守参数。

RTX 5080 16GB 推荐首跑参数：

```text
模式：text-to-video
分辨率：512x512 或 832x480
帧数 / length：49
steps：20-30
CFG：4-6
seed：固定一个，方便对比
```

首跑 prompt：

```text
A cinematic shot of a young adult woman standing in a rainy neon street at night, subtle head movement, natural blinking, soft wind moving her hair, shallow depth of field, realistic lighting, detailed face, smooth motion
```

Negative prompt：

```text
low quality, blurry, distorted face, bad hands, extra fingers, deformed body, flickering, jitter, watermark, text, logo
```

提交队列，等待输出。

## 10. 如果爆显存

按这个顺序降低参数：

```text
1. 降帧数：81 -> 49
2. 降分辨率：832x480 -> 512x512
3. 降 steps：30 -> 20
4. 关闭其他占用显卡的程序
5. 失败后重启 ComfyUI
```

不要第一时间怀疑模型文件坏了。视频生成本来就很吃显存。

## 11. 第一次图生视频测试

文生视频跑通后，再试图生视频。

准备一张输入图：

```text
分辨率：832x480、768x512、512x512，或者其他适合视频的比例
主体：脸部/身体清晰
风格：尽量接近你想生成的视频风格
```

在工作流里：

```text
1. 启用或连接 Load Image 节点。
2. 上传参考图。
3. 在 Wan 图生视频 latent 节点里设置尺寸和 length。
4. prompt 主要描述动作，不要把角色描述成另一个人。
```

适合图生视频的 prompt：

```text
The character slowly turns her head toward the camera, natural blinking, gentle breathing, hair slightly moving in the wind, cinematic lighting, smooth subtle motion
```

尽量避免这种和输入图冲突的 prompt：

```text
make her a different person
change the whole outfit
change the face
fast action scene
large camera spin
```

## 12. 首次成功后怎么提质量

第一次 49 帧成功后，再逐步提高：

```text
49 frames -> 81 frames
512x512 -> 832x480
20 steps -> 30 steps
简单 prompt -> 更详细 prompt
```

一次只改一个变量。这样失败或变好时，你才知道是哪一项造成的。

## 13. 什么时候尝试 14B

只有在 5B 工作流稳定后，再尝试 14B。

14B 的画质上限通常高于 5B，但也重很多。

RTX 5080 16GB 优先考虑：

```text
14B fp8
14B GGUF Q5/Q6/Q8
开启 offload 的工作流
```

不要一开始就尝试：

```text
14B fp16
高分辨率
长帧数
```

大概可以这样理解：

```text
14B fp16：质量最好，但对 16GB 显存很重
14B fp8：质量不错，更现实
14B GGUF Q6/Q5：质量和显存比较平衡
14B GGUF Q4：更省显存，但质量可能下降
5B fp16：最实用的首跑基线
```

建议用 5B 找构图、动作和 prompt，再用 14B 优化版本尝试最终质量。

## 14. 什么时候安装 WanVideoWrapper

后面如果你想要这些能力，再安装 Kijai 的 WanVideoWrapper：

```text
GGUF 模型加载
WanAnimate
FantasyTalking
MultiTalk
VACE
高级 Wan 工作流
实验性控制功能
```

不要在官方 5B 工作流跑通前安装它。它很强，但会显著增加复杂度。

仓库：

```text
https://github.com/kijai/ComfyUI-WanVideoWrapper
```

## 15. 后续对口型工作流

Wan2.2 本身不是主要的对口型工具。

推荐对口型流程：

```text
1. 用 Wan2.2 生成角色图或无声视频。
2. 用 TTS 生成台词音频。
3. 用 MuseTalk / LatentSync / EchoMimic / MultiTalk 做口型同步。
4. 合成音频和视频。
```

第一次搭 Wan2.2 时先跳过对口型。先把无声视频跑通。

## 16. 后续视频配音

Wan2.2 默认输出无声视频。

后续如果要给视频生成声音：

```text
video -> MMAudio / FoleyCrafter -> audio
video + audio -> ffmpeg -> final mp4
```

合成示例：

```text
ffmpeg -i video.mp4 -i audio.wav -c:v copy -c:a aac -shortest final.mp4
```

## 17. 第一天操作清单

按这个 checklist 做：

```text
[ ] 确认 ComfyUI 能打开：http://pc.jericx.xyz:48000/
[ ] 确认存在 Wan2.2 5B 模板
[ ] 找到真正的 ComfyUI 根目录
[ ] 创建/检查 models/diffusion_models
[ ] 创建/检查 models/text_encoders
[ ] 创建/检查 models/vae
[ ] 从第 2 节直链下载 wan2.2_ti2v_5B_fp16.safetensors
[ ] 从第 2 节直链下载 umt5_xxl_fp8_e4m3fn_scaled.safetensors
[ ] 从第 2 节直链下载 wan2.2_vae.safetensors
[ ] 把 3 个文件放进正确模型目录
[ ] 重启 ComfyUI
[ ] 加载 Wan2.2 5B 模板
[ ] 在加载器节点里选择 3 个模型文件
[ ] 用 512x512 或 832x480、49 帧跑第一次文生视频
[ ] 如果成功，保存这个可用工作流
[ ] 再尝试图生视频
[ ] 最后再考虑 14B 或 WanVideoWrapper
```

## 18. 快速排错表

```text
问题：模型没有出现在下拉框
处理：目录放错、页面没刷新，或者 ComfyUI 需要重启

问题：红色缺失节点
处理：更新 ComfyUI，然后重启

问题：CUDA out of memory
处理：降低帧数、降低分辨率、降低 steps，然后重启 ComfyUI

问题：视频闪烁严重
处理：简化 prompt，降低动作幅度，减少场景变化

问题：角色身份漂移
处理：用图生视频，只描述动作，保持 prompt 一致

问题：输出没有声音
处理：这是正常的；Wan2.2 默认生成无声视频
```

## 19. 推荐首个目标

你的第一个成功目标应该是：

```text
Wan2.2 TI2V 5B
832x480
49 frames
20-30 steps
无声视频输出
```

跑通后，再继续：

```text
图生视频 -> 优化 prompt -> 增加帧数 -> 14B 优化版 -> 配音/对口型
```
