# Wan2.2 14B 单首帧图生视频工作流说明

本目录已经准备了两个 14B I2V 单首帧工作流：

```text
WAN22_14B_I2V_first_frame.json
WAN22_14B_I2V_vertical_480x832_49f.json
```

推荐先导入：

```text
WAN22_14B_I2V_vertical_480x832_49f.json
```

这个版本默认参数已经改成：

```text
width: 480
height: 832
length: 49
```

适合竖屏参考图和 RTX 5080 16GB 首跑。

## 不建议只 Ctrl+B 关闭尾帧

首尾帧工作流使用的是：

```text
WanFirstLastFrameToVideo
```

单首帧图生视频使用的是：

```text
WanImageToVideo
```

这两个节点的输入和生成逻辑不完全一样。把首尾帧工作流里的尾帧 `Load Image` 用 `Ctrl+B` 关闭，不等于稳定的单首帧 I2V，可能出现：

```text
节点缺输入
仍然引用旧缓存图片
首尾帧约束逻辑残留
运动不自然
报错或生成结果不稳定
```

所以如果你只想用一张参考图，建议直接用 14B I2V 工作流。

## 需要的模型

这个工作流使用 Wan2.2 14B I2V fp8。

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

## 怎么导入

在 ComfyUI WebUI 中：

```text
Workflow -> Open
```

选择：

```text
E:\projects\comfy\WAN22_14B_I2V_vertical_480x832_49f.json
```

导入后在 `Load Image` 节点放你的首帧参考图。

## 推荐首跑参数

```text
width: 480
height: 832
length: 49
fps: 16
CFG: 4-5
steps: 24-32
```

如果画质脏，优先尝试：

```text
CFG 降到 4-5
不用 LightX2V 4-step 加速分支
参考图用 PNG
prompt 简化，只描述一个动作
```

## 示例 prompt

```text
The character in the reference image slowly moves with subtle natural motion. She blinks gently, breathes softly, her long hair sways slightly, the fabric moves naturally, same face, same hairstyle, same headphones, same cat ears, same bedroom background, same blue moonlight, clean line art, sharp details, smooth shading, consistent colors, stable anime style, no scene cut.
```

负面 prompt：

```text
low quality, blurry, noisy, grainy, dirty image, muddy colors, washed out, jpeg artifacts, compression artifacts, pixelated, flickering, jitter, inconsistent colors, unstable lighting, distorted face, changing face, bad anatomy, bad hands, extra fingers, missing fingers, watermark, text, logo
```
