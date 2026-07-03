# WD14 MCP Service

一个用于 WD14 反推图片标签的 MCP 服务。端口、模型路径、标签路径都在 `config.toml` 中配置，路径必须使用相对路径。

## 目录

```text
.
  config.toml
  models/
    wd-eva02-large-tagger-v3/
      model.onnx
      selected_tags.csv
  wd14_mcp/
    server.py
    tagger.py
    config.py
```

## 安装

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -e .
```

把 WD14 ONNX 模型和 `selected_tags.csv` 放到 `models/wd-eva02-large-tagger-v3/` 下，或修改 `config.toml` 里的相对路径。

## 启动

```powershell
.\.venv\Scripts\python -m wd14_mcp.server --config config.toml
```

默认配置会用 SSE transport 监听：

```text
127.0.0.1:8765
```

Windows 下也可以静默启动 WD14 MCP：

```text
script/start-wd14-mcp-hidden.vbs
```

日志会写入：

```text
logs/wd14-mcp.log
logs/wd14-mcp-server.log
logs/wd14-mcp-transcript.log
```

需要停止后台服务时双击：

```text
script/stop-wd14-mcp-hidden.vbs
```

也可以双击先启动 WD14 MCP，再静默启动 ComfyUI：

```text
start-comfy.vbs
```

这个脚本等价于原 `run_nvidia_gpu.bat` 的命令，但额外加了：

```text
--disable-auto-launch
```

所以不会自动打开浏览器。启动日志分别在：

```text
logs/start-comfy.log
logs/start-comfy-transcript.log
logs/comfyui.log
```

停止脚本的 PowerShell 输出会写入：

```text
logs/stop-wd14-mcp-transcript.log
```

如果要同时停止 WD14 MCP 和 ComfyUI，双击：

```text
stop-comfy.vbs
```

日志会写入：

```text
logs/stop-comfy.log
logs/stop-comfy-transcript.log
```

## 工具

- `wd14_tag_image_base64`: 传入 base64 或 data URL，返回 prompt、general tags、character tags、rating tags。
- `wd14_tag_image_url`: 传入 HTTP/HTTPS 图片 URL，服务端下载图片后返回 prompt、general tags、character tags、rating tags。

示例参数：

```json
{
  "image_base64": "data:image/png;base64,iVBORw0KGgo...",
  "general_threshold": 0.35,
  "character_threshold": 0.85,
  "include_rating": false
}
```

```json
{
  "image_url": "https://example.com/image.png",
  "general_threshold": 0.35,
  "character_threshold": 0.85,
  "include_rating": false
}
```
