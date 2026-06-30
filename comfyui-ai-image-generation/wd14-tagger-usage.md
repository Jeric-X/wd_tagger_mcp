---
name: wd14-tagger-usage
description: 使用 wd_tagger MCP 服务对二次元图片进行 WD14 反推，提取 Danbooru 标签。禁止直接调用 wd14_tag_image_base64 工具，必须通过 MCP JSON-RPC over SSE 手动调用。
---

# WD14 Tagger 反推指南

## 触发条件

以下任一情况激活此 skill：
- 用户发送二次元/动漫风格图片并要求「反推」「打标签」「提取标签」「WD14」「tagger」
- 用户需要从一张二次元图片获取 Danbooru 标签用于后续 AI 生图
- 用户说「看看这张图有什么标签」等类似请求

## 核心规则：不要直接用工具

`wd14_tag_image_base64` 工具直接调用会因 base64 过长（>33万字符）导致 **Incorrect padding** 错误。

正确作法：通过 Python 脚本走 MCP JSON-RPC over SSE 协议手动调用。

## 调用流程

### Step 1: 获取图片

```python
# 先调用 get_session_images() 获取 image_id
# 用 image_id 对应的 url 下载图片到沙盒
import requests
resp = requests.get(image_url, timeout=30)
with open("input.jpg", "wb") as f:
    f.write(resp.content)
```

### Step 2: 压缩图片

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

### Step 3: MCP JSON-RPC 调用

**必须先 initialize，否则所有调用都报 `Invalid request parameters`。**

完整流程：SSE connect → initialize → initialized notification → tools/call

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

- 图片最大 512x512 即可，更大尺寸不会显著提升准确率但会大幅增加 base64 体积
- 服务地址：`http://pc.jericx.xyz:48765/sse`（SSE）→ `/messages/?session_id=xxx`（消息端点）
- 服务版本：wd14-tagger v1.28.1，协议版本 `2024-11-05`
- 必须在同一个 Python 进程中完成 SSE 连接和 JSON-RPC 调用（session 绑定）
- 返回的部分标签可能是问号 `?` 或 `??`，这些是模型不确定的标签，向用户展示时过滤掉
