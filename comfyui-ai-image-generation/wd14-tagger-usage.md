---
name: wd14-tagger-usage
description: 使用 wd_tagger MCP 服务对二次元图片进行 WD14 反推，提取 Danbooru 标签。优先调用支持图片 URL 的函数；本地图片先查找能否转成外部可访问 URL，最后才压缩图片后用 base64 手动调用。
---

# WD14 Tagger 反推指南

## 触发条件

以下任一情况激活此 skill：
- 用户发送二次元/动漫风格图片并要求「反推」「打标签」「提取标签」「WD14」「tagger」
- 用户需要从一张二次元图片获取 Danbooru 标签用于后续 AI 生图
- 用户说「看看这张图有什么标签」等类似请求

## 核心规则：优先 URL，base64 作为兜底

1. **优先使用带 URL 的函数**：只要图片有可由服务端访问的 HTTP/HTTPS URL，就调用 `wd14_tag_image_url`，传入 `image_url`。
2. **不要为已有 URL 的图片转 base64**：URL 调用由服务端下载图片，避免长 base64 传输造成 padding、长度、截断等问题。
3. **本地图片先尝试转 URL**：如果图片存在本地路径，先查找当前环境/工具中是否有“上传、托管、分享、附件发布、静态文件服务”等能力，可把本地路径转换成 wd14 服务端可访问的 HTTP/HTTPS URL；成功后仍调用 `wd14_tag_image_url`。
4. **只有无法获得可访问 URL 时才使用 base64**：例如已经检查过当前可用工具，确认无法把本地路径、沙盒文件、会话附件或内存图片发布/转换为 wd14 服务端可访问的 HTTP/HTTPS URL；或者生成的 URL 需要前端鉴权、不是 HTTP/HTTPS、或 wd14 服务端无法访问。
5. **base64 必须先手动压缩图片**：把图片缩放到最大 512x512，再编码为 base64 或 data URL 后调用 `wd14_tag_image_base64`。

MCP 调用仍通过 Python 脚本走 JSON-RPC over SSE 协议完成。

## 调用流程

### Step 1: 判断图片来源

- 如果有 HTTP/HTTPS 图片 URL：直接进入 Step 2A。
- 如果只有本地文件路径：先进入 Step 2B，查找是否能把本地路径转换为外部可访问 URL；成功后进入 Step 2A，失败才进入 Step 2C。
- 如果只有内存图片且没有 URL：进入 Step 2C，先压缩再 base64。
- 如果是会话图片：优先从 `get_session_images()` 取得 image URL；拿不到可用 URL 时可下载到本地，但下载后仍按本地文件路径进入 Step 2B，先尝试转换为可访问 URL。

### Step 2A: URL 优先调用

`wd14_tag_image_url` 参数示例：

```json
{
  "image_url": "https://example.com/image.png",
  "general_threshold": 0.35,
  "character_threshold": 0.85,
  "include_rating": false
}
```

### Step 2B: 本地路径先尝试转换为可访问 URL

当图片在本地时，不要立刻转 base64。先检查当前可用工具或环境是否提供以下能力：

- 上传本地文件并返回 HTTP/HTTPS URL
- 将本地文件作为会话附件发布并取得可访问 URL
- 通过已有静态文件服务、ComfyUI 文件服务或临时文件服务暴露该图片

拿到 URL 后，必须回到 Step 2A 使用 `wd14_tag_image_url`。只有确认没有可用工具、生成的 URL 不是 HTTP/HTTPS、或 wd14 服务端无法访问该 URL 时，才继续 Step 2C。

### Step 2C: base64 兜底前先获取并压缩图片

```python
# 先调用 get_session_images() 获取 image_id
# 用 image_id 对应的 url 下载图片到沙盒
import requests
resp = requests.get(image_url, timeout=30)
with open("input.jpg", "wb") as f:
    f.write(resp.content)
```

```python
from PIL import Image

img = Image.open("input.jpg")
# 缩放到 512x512，质量和速度最佳平衡点
img = img.resize((512, 512), Image.LANCZOS)
img.save("input_512.jpg", quality=85)

import base64
with open("input_512.jpg", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()
# b64 长度通常在 5-10 万字符，稳定传输
```

### Step 3: MCP JSON-RPC 调用（base64 兜底）

**必须先 initialize，否则所有调用都报 `Invalid request parameters`。**

完整流程：SSE connect → initialize → initialized notification → tools/call。

执行到此步骤时，应已确认没有可用的 HTTP/HTTPS 图片 URL，且无法通过当前工具把本地图片转换为 wd14 服务端可访问 URL。以下演示代码保持为 base64 兜底调用。

```python
import json, threading, time, queue, requests

response_queue = queue.Queue()
message_url = [None]

def sse_listener():
    resp = requests.get("http://pc.jericx.xyz:48765/sse", stream=True, timeout=300)
    for line in resp.iter_lines(decode_unicode=True):
        if line.startswith("data: "):
            data = line[6:]
            if "/messages/" in data:
                message_url[0] = "http://pc.jericx.xyz:48765" + data
            else:
                try:
                    msg = json.loads(data)
                    response_queue.put(msg)
                except:
                    pass

# 启动 SSE 监听线程
t = threading.Thread(target=sse_listener, daemon=True)
t.start()
time.sleep(2)

# 1) Initialize（必需，否则后续调用全部 32602 错误）
requests.post(message_url[0], json={
    "jsonrpc": "2.0", "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1.0"}
    }
}, timeout=10)
response_queue.get(timeout=15)  # 消费 initialize 响应

# 2) 发送 initialized 通知
requests.post(message_url[0], json={
    "jsonrpc": "2.0",
    "method": "notifications/initialized"
}, timeout=5)

# 3) 调用 wd14_tag_image_base64
requests.post(message_url[0], json={
    "jsonrpc": "2.0", "id": 2,
    "method": "tools/call",
    "params": {
        "name": "wd14_tag_image_base64",
        "arguments": {"image_base64": b64}
    }
}, timeout=10)

result = response_queue.get(timeout=120)
data = json.loads(result["result"]["content"][0]["text"])
# data 结构: {"prompt": "...", "general": [...], "characters": [...], "ratings": [...]}
```

### Step 4: 解析结果

返回 JSON 结构：
- `prompt`: 逗号分隔的完整标签串（可直接用于生图）
- `general`: 通用标签数组，每个含 `tag`、`score`、`category`
- `characters`: 角色标签数组（如果有识别到）
- `ratings`: 分级标签数组

**呈现给用户时**：只显示 prompt 和高置信标签（score ≥ 0.7），低分标签省略。

## 注意事项

- `wd14_tag_image_url` 只接受 HTTP/HTTPS URL，且服务端必须能访问该 URL
- 图片有 URL 时必须优先调用 `wd14_tag_image_url`
- 图片只有本地路径时，必须先尝试用可用工具转换为 wd14 服务端可访问 URL
- base64 仅作为最终兜底路径；图片最大 512x512 即可，更大尺寸不会显著提升准确率但会大幅增加 base64 体积
- 不要直接传原图 base64，过长 payload 容易导致 padding、截断或请求失败
- 服务地址：`http://pc.jericx.xyz:48765/sse`（SSE）→ `/messages/?session_id=xxx`（消息端点）
- 服务版本：wd14-tagger v1.28.1，协议版本 `2024-11-05`
- 必须在同一个 Python 进程中完成 SSE 连接和 JSON-RPC 调用（session 绑定）
- 返回的部分标签可能是问号 `?` 或 `??`，这些是模型不确定的标签，向用户展示时过滤掉
