# WD14 MCP Service

一个专用于 WD14 反推图片标签的 MCP 服务。支持通过 base64/data URL 或 HTTP/HTTPS URL 提交图片。端口、模型路径和标签路径都在 `config.toml` 中配置，其中文件路径必须使用相对路径。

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

建议在 Python 虚拟环境中安装和运行本项目。在项目根目录安装：

```text
python -m pip install -e .
```

## 模型下载

默认配置使用 Hugging Face 上的 [SmilingWolf/wd-eva02-large-tagger-v3](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3/tree/main)。只需下载以下两个文件：

- [model.onnx](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3/resolve/main/model.onnx?download=true)：ONNX 模型权重，约 1.26 GB。
- [selected_tags.csv](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3/resolve/main/selected_tags.csv?download=true)：与模型匹配的标签和分类信息。

下载后按以下目录结构放置：

```text
models/
  wd-eva02-large-tagger-v3/
    model.onnx
    selected_tags.csv
```

本服务通过 ONNX Runtime 载入 `model.onnx`，不需要下载仓库中的 `model.safetensors` 或 `model.msgpack`。如果将文件放在其他位置，请同步修改 `config.toml` 中的 `model_path` 和 `tags_path`；这两个配置项必须使用相对于 `config.toml` 的路径。

## 启动

在项目根目录启动 MCP 服务：

```text
python -m wd14_mcp.server --config config.toml
```

该命令会在当前终端中前台运行服务。当前 `config.toml` 使用 SSE transport，监听地址为：

```text
0.0.0.0:48765
```

服务日志写入 `config.toml` 中 `[logging].log_path` 指定的文件，默认为：

```text
logs/wd14-mcp-server.log
```

要停止服务，在运行它的终端中按 `Ctrl+C`。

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
