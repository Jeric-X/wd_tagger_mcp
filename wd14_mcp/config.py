from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class ServerConfig:
    name: str
    host: str
    port: int
    transport: str


@dataclass(frozen=True)
class ModelConfig:
    model_path: Path
    tags_path: Path
    input_size: int


@dataclass(frozen=True)
class TaggingConfig:
    general_threshold: float
    character_threshold: float
    include_rating: bool
    replace_underscore: bool
    sort_by_score: bool


@dataclass(frozen=True)
class LoggingConfig:
    log_path: Path
    level: str


@dataclass(frozen=True)
class AppConfig:
    server: ServerConfig
    model: ModelConfig
    tagging: TaggingConfig
    logging: LoggingConfig
    base_dir: Path


def _resolve_relative(base_dir: Path, raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        raise ValueError(f"Path must be relative, got absolute path: {raw_path}")
    return (base_dir / path).resolve()


def load_config(config_path: str | Path = "config.toml") -> AppConfig:
    path = Path(config_path).resolve()
    with path.open("rb") as file:
        data = tomllib.load(file)

    base_dir = path.parent
    server = data.get("server", {})
    model = data.get("model", {})
    tagging = data.get("tagging", {})
    logging = data.get("logging", {})

    transport = str(server.get("transport", "sse")).lower()
    if transport not in {"sse", "stdio"}:
        raise ValueError("server.transport must be either 'sse' or 'stdio'")

    return AppConfig(
        server=ServerConfig(
            name=str(server.get("name", "wd14-tagger")),
            host=str(server.get("host", "127.0.0.1")),
            port=int(server.get("port", 8765)),
            transport=transport,
        ),
        model=ModelConfig(
            model_path=_resolve_relative(base_dir, str(model["model_path"])),
            tags_path=_resolve_relative(base_dir, str(model["tags_path"])),
            input_size=int(model.get("input_size", 448)),
        ),
        tagging=TaggingConfig(
            general_threshold=float(tagging.get("general_threshold", 0.35)),
            character_threshold=float(tagging.get("character_threshold", 0.85)),
            include_rating=bool(tagging.get("include_rating", False)),
            replace_underscore=bool(tagging.get("replace_underscore", True)),
            sort_by_score=bool(tagging.get("sort_by_score", True)),
        ),
        logging=LoggingConfig(
            log_path=_resolve_relative(
                base_dir,
                str(logging.get("log_path", "logs/wd14-mcp-server.log")),
            ),
            level=str(logging.get("level", "INFO")).upper(),
        ),
        base_dir=base_dir,
    )
