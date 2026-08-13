from __future__ import annotations

import argparse
import inspect
import logging
import os
from typing import Any

from mcp.server.fastmcp import FastMCP

from wd_tagger_mcp.config import AppConfig, load_config
from wd_tagger_mcp.tagger import WDTagger


logger = logging.getLogger(__name__)


def configure_logging(config: AppConfig) -> None:
    config.logging.log_path.parent.mkdir(parents=True, exist_ok=True)
    level = getattr(logging, config.logging.level, logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(config.logging.log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(file_handler)

    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access", "mcp"):
        logging.getLogger(logger_name).addHandler(file_handler)


def create_mcp(config: AppConfig) -> FastMCP:
    os.environ.setdefault("FASTMCP_HOST", config.server.host)
    os.environ.setdefault("FASTMCP_PORT", str(config.server.port))

    fastmcp_kwargs: dict[str, Any] = {}
    fastmcp_params = inspect.signature(FastMCP).parameters
    if "host" in fastmcp_params:
        fastmcp_kwargs["host"] = config.server.host
    if "port" in fastmcp_params:
        fastmcp_kwargs["port"] = config.server.port

    mcp = FastMCP(config.server.name, **fastmcp_kwargs)
    tagger = WDTagger(
        model_path=config.model.model_path,
        tags_path=config.model.tags_path,
    )
    logger.info(
        "WD Tagger loaded: model=%s tags=%s input_size=%s",
        config.model.model_path,
        config.model.tags_path,
        tagger.input_size,
    )

    @mcp.tool()
    def wd_tagger_tag_image_base64(
        image_base64: str,
        general_threshold: float | None = None,
        character_threshold: float | None = None,
        include_rating: bool | None = None,
    ) -> dict[str, Any]:
        """Tag an image from base64 or a data URL using WD Tagger."""
        effective_general_threshold = (
            general_threshold
            if general_threshold is not None
            else config.tagging.general_threshold
        )
        effective_character_threshold = (
            character_threshold
            if character_threshold is not None
            else config.tagging.character_threshold
        )
        effective_include_rating = (
            include_rating if include_rating is not None else config.tagging.include_rating
        )
        logger.info(
            "wd_tagger_tag_image_base64 called: payload_chars=%s general_threshold=%s character_threshold=%s include_rating=%s",
            len(image_base64),
            effective_general_threshold,
            effective_character_threshold,
            effective_include_rating,
        )
        try:
            result = tagger.tag_image_base64(
                image_base64=image_base64,
                general_threshold=effective_general_threshold,
                character_threshold=effective_character_threshold,
                include_rating=effective_include_rating,
                replace_underscore=config.tagging.replace_underscore,
                sort_by_score=config.tagging.sort_by_score,
            )
            logger.info(
                "wd_tagger_tag_image_base64 completed: general=%s characters=%s ratings=%s",
                len(result["general"]),
                len(result["characters"]),
                len(result["ratings"]),
            )
            return result
        except Exception:
            logger.exception("wd_tagger_tag_image_base64 failed")
            raise

    @mcp.tool()
    def wd_tagger_tag_image_url(
        image_url: str,
        general_threshold: float | None = None,
        character_threshold: float | None = None,
        include_rating: bool | None = None,
    ) -> dict[str, Any]:
        """Download and tag an image from an HTTP or HTTPS URL using WD Tagger."""
        effective_general_threshold = (
            general_threshold
            if general_threshold is not None
            else config.tagging.general_threshold
        )
        effective_character_threshold = (
            character_threshold
            if character_threshold is not None
            else config.tagging.character_threshold
        )
        effective_include_rating = (
            include_rating if include_rating is not None else config.tagging.include_rating
        )
        logger.info(
            "wd_tagger_tag_image_url called: url=%s general_threshold=%s character_threshold=%s include_rating=%s",
            image_url,
            effective_general_threshold,
            effective_character_threshold,
            effective_include_rating,
        )
        try:
            result = tagger.tag_image_url(
                image_url=image_url,
                general_threshold=effective_general_threshold,
                character_threshold=effective_character_threshold,
                include_rating=effective_include_rating,
                replace_underscore=config.tagging.replace_underscore,
                sort_by_score=config.tagging.sort_by_score,
            )
            logger.info(
                "wd_tagger_tag_image_url completed: general=%s characters=%s ratings=%s",
                len(result["general"]),
                len(result["characters"]),
                len(result["ratings"]),
            )
            return result
        except Exception:
            logger.exception("wd_tagger_tag_image_url failed")
            raise

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="Run WD Tagger MCP service")
    parser.add_argument("--config", default="config.toml", help="Path to config.toml")
    args = parser.parse_args()

    config = load_config(args.config)
    configure_logging(config)
    logger.info(
        "Starting WD Tagger MCP server: host=%s port=%s transport=%s",
        config.server.host,
        config.server.port,
        config.server.transport,
    )
    mcp = create_mcp(config)
    mcp.run(transport=config.server.transport)


if __name__ == "__main__":
    main()
