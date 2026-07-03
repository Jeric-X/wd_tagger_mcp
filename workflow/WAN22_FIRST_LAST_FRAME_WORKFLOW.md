# Wan2.2 首尾帧图生视频工作流说明

本目录已经准备了两个可导入 ComfyUI 的首尾帧工作流：

```text
WAN22_14B_FLF2V_first_last_frame.json
WAN22_14B_FLF2V_vertical_480x832_49f.json
```

推荐你先导入：

```text
WAN22_14B_FLF2V_vertical_480x832_49f.json
```

这个版本已经把首尾帧视频尺寸改成：

```text
width: 480
height: 832
length: 49
```

更适合竖屏参考图和 RTX 5080 16GB 首跑。

## 1. 这个工作流是什么

它不是普通 I2V，而是 **首尾帧图生视频**：

```text
首帧图片 + 尾帧图片 + prompt -> 中间过渡视频
```

核心节点是：

```text
WanFirstLastFrameToVideo
```

普通 `video_wan2_2_5B_ti2v` 工作流里的 `Wan22ImageToVideoLatent` 只有一张 `start_image`，不能直接做真正的首尾帧。

## 2. 需要准备的模型

这个官方 FLF2V 模板使用的是 Wan2.2 14B I2V fp8，不是 5B。

放置路径：

```text
ComfyUI/
  models/
    text_encoders/
      umt5_xxl_fp8_e4m3fn_scaled.safetensors

    diffusion_models/
      wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors
      wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors

    vae/
      wan_2.1_vae.safetensors
```

下载链接：

```text
https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
```

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors
```

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors
```

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors
```

模板里还包含 LightX2V 4-step 加速分支。首跑可以先不用。后面如果要启用加速分支，再下载：

```text
ComfyUI/
  models/
    loras/
      wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors
      wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors
```

下载链接：

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors
```

```text
https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors
```

## 3. 怎么导入

在 ComfyUI WebUI 中：

```text
Workflow -> Open
```

选择：

```text
E:\projects\comfy\WAN22_14B_FLF2V_vertical_480x832_49f.json
```

如果导入后有红色节点，先更新 ComfyUI。

## 4. 怎么放首帧和尾帧

工作流里会有两个 `Load Image` 节点：

```text
start image / first frame
end image / last frame
```

使用方式：

```text
首帧：放原始参考图
尾帧：放你希望视频结束时的状态图
```

例如做“床单滑落”：

```text
首帧：床单位置较高
尾帧：床单位置更低，但构图、脸、姿势、背景尽量不变
```

首尾帧差异越小，过渡越稳。

## 5. 推荐 prompt

用于测试布料运动的安全版 prompt：

```text
The character gradually transitions from the first frame to the last frame. The white bedsheet slowly slips downward, forming soft natural folds. Her expression remains shy and sleepy, she blinks naturally, breathes softly, long white hair gently sways, cat ears twitch subtly, same face, same hairstyle, same headphones, same cat ears, same bedroom background, blue moonlight, smooth fabric motion, stable anime style, no scene cut.
```

负面 prompt：

```text
bad anatomy, bad hands, extra fingers, missing fingers, extra arms, extra legs, distorted face, changing face, changing hairstyle, changing headphones, changing cat ears, deformed body, broken limbs, flickering, jitter, sudden motion, fast camera movement, scene cut, blurry, low quality, watermark, text, logo
```

## 6. 首跑参数建议

竖屏首跑：

```text
width: 480
height: 832
length: 49
fps: 16
steps: 20-30
```

如果爆显存：

```text
length: 49 保持不变
width/height 降到 384x672 或 416x736
关闭其他占用显卡的软件
重启 ComfyUI
```

如果跑通后想提质量：

```text
480x832 -> 544x960
49 frames -> 81 frames
```

一次只改一个参数。

## 7. 重要注意事项

首尾帧只适合控制一个主要变化。

适合：

```text
床单位置变化
表情变化
轻微转头
镜头慢推
手部小幅动作
```

不适合一次同时改变：

```text
角色身份
背景
大姿势
服装
镜头角度
复杂动作
```

如果首尾帧差太大，Wan2.2 很容易出现中间帧扭曲、闪烁或身份漂移。
