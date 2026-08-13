from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import base64
import csv
import io
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from typing import Any

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps


RATING_CATEGORY = 9
GENERAL_CATEGORY = 0
CHARACTER_CATEGORY = 4
MAX_IMAGE_DOWNLOAD_BYTES = 25 * 1024 * 1024
IMAGE_DOWNLOAD_TIMEOUT_SECONDS = 30
KAOMOJI_TAGS = {
    "0_0",
    "(o)_(o)",
    "+_+",
    "+_-",
    "._.",
    "<o>_<o>",
    "<|>_<|>",
    "=_=",
    ">_<",
    "3_3",
    "6_9",
    ">_o",
    "@_@",
    "^_^",
    "o_o",
    "u_u",
    "x_x",
    "|_|",
    "||_||",
}


@dataclass(frozen=True)
class TagInfo:
    name: str
    category: int


class WDTagger:
    def __init__(self, model_path: Path, tags_path: Path):
        if not model_path.exists():
            raise FileNotFoundError(f"WD Tagger model not found: {model_path}")
        if not tags_path.exists():
            raise FileNotFoundError(f"WD Tagger tags csv not found: {tags_path}")

        self.tags = self._load_tags(tags_path)
        self.session = ort.InferenceSession(
            str(model_path),
            providers=self._available_providers(),
        )
        self.input_name, self.output_name, self.input_size = self._inspect_model()

    def _available_providers(self) -> list[str]:
        providers = ort.get_available_providers()
        preferred = ["CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider"]
        selected = [provider for provider in preferred if provider in providers]
        return selected or providers

    def _load_tags(self, tags_path: Path) -> list[TagInfo]:
        with tags_path.open("r", newline="", encoding="utf-8") as file:
            rows = csv.DictReader(file)
            required_columns = {"name", "category"}
            if not rows.fieldnames or not required_columns.issubset(rows.fieldnames):
                raise ValueError(
                    "WD Tagger tags csv must contain name and category columns"
                )
            return [
                TagInfo(name=row["name"], category=int(row["category"]))
                for row in rows
            ]

    def _inspect_model(self) -> tuple[str, str, int]:
        inputs = self.session.get_inputs()
        outputs = self.session.get_outputs()
        if len(inputs) != 1 or len(outputs) != 1:
            raise ValueError(
                "WD Tagger ONNX model must have exactly one input and one output"
            )

        model_input = inputs[0]
        model_output = outputs[0]
        input_shape = model_input.shape
        output_shape = model_output.shape

        if model_input.type != "tensor(float)":
            raise ValueError("WD Tagger ONNX input must be a float tensor")
        if model_output.type != "tensor(float)":
            raise ValueError("WD Tagger ONNX output must be a float tensor")
        if len(input_shape) != 4:
            raise ValueError("WD Tagger ONNX input must use NHWC layout")

        _, height, width, channels = input_shape
        if not isinstance(height, int) or not isinstance(width, int):
            raise ValueError("WD Tagger ONNX input height and width must be fixed")
        if height != width or channels != 3:
            raise ValueError(
                "WD Tagger ONNX input must have shape [batch, size, size, 3]"
            )

        if len(output_shape) != 2 or not isinstance(output_shape[-1], int):
            raise ValueError("WD Tagger ONNX output must have shape [batch, tags]")
        if output_shape[-1] != len(self.tags):
            raise ValueError(
                "WD Tagger model output count does not match tags csv: "
                f"{output_shape[-1]} != {len(self.tags)}"
            )

        return model_input.name, model_output.name, height

    def tag_image_base64(
        self,
        image_base64: str,
        general_threshold: float,
        character_threshold: float,
        include_rating: bool,
        replace_underscore: bool,
        sort_by_score: bool,
    ) -> dict[str, Any]:
        if "," in image_base64 and image_base64.lstrip().startswith("data:"):
            image_base64 = image_base64.split(",", 1)[1]
        payload = base64.b64decode(image_base64)
        with Image.open(io.BytesIO(payload)) as image:
            return self.tag_image(
                image=image,
                general_threshold=general_threshold,
                character_threshold=character_threshold,
                include_rating=include_rating,
                replace_underscore=replace_underscore,
                sort_by_score=sort_by_score,
            )

    def tag_image_url(
        self,
        image_url: str,
        general_threshold: float,
        character_threshold: float,
        include_rating: bool,
        replace_underscore: bool,
        sort_by_score: bool,
    ) -> dict[str, Any]:
        payload = self._download_image_url(image_url)
        with Image.open(io.BytesIO(payload)) as image:
            return self.tag_image(
                image=image,
                general_threshold=general_threshold,
                character_threshold=character_threshold,
                include_rating=include_rating,
                replace_underscore=replace_underscore,
                sort_by_score=sort_by_score,
            )

    def tag_image(
        self,
        image: Image.Image,
        general_threshold: float,
        character_threshold: float,
        include_rating: bool,
        replace_underscore: bool,
        sort_by_score: bool,
    ) -> dict[str, Any]:
        tensor = self._preprocess(image)
        scores = self.session.run(
            [self.output_name],
            {self.input_name: tensor},
        )[0][0]

        general: list[dict[str, Any]] = []
        characters: list[dict[str, Any]] = []
        ratings: list[dict[str, Any]] = []

        for tag, score in zip(self.tags, scores):
            value = float(score)
            item = {
                "tag": self._format_tag(tag.name, replace_underscore),
                "raw_tag": tag.name,
                "score": value,
            }
            if tag.category == RATING_CATEGORY:
                if include_rating:
                    ratings.append({**item, "category": "rating"})
            elif tag.category == CHARACTER_CATEGORY:
                if value > character_threshold:
                    characters.append({**item, "category": "character"})
            elif tag.category == GENERAL_CATEGORY and value > general_threshold:
                general.append({**item, "category": "general"})

        if sort_by_score:
            general.sort(key=lambda item: item["score"], reverse=True)
            characters.sort(key=lambda item: item["score"], reverse=True)
            ratings.sort(key=lambda item: item["score"], reverse=True)

        prompt_tags = [item["tag"] for item in general]
        character_tags = [item["tag"] for item in characters]

        return {
            "prompt": ", ".join(character_tags + prompt_tags),
            "general": general,
            "characters": characters,
            "ratings": ratings,
        }

    def _preprocess(self, image: Image.Image) -> np.ndarray:
        image = ImageOps.exif_transpose(image).convert("RGBA")
        opaque_canvas = Image.new("RGBA", image.size, (255, 255, 255, 255))
        opaque_canvas.alpha_composite(image)
        image = opaque_canvas.convert("RGB")
        width, height = image.size
        side = max(width, height)

        canvas = Image.new("RGB", (side, side), (255, 255, 255))
        canvas.paste(image, ((side - width) // 2, (side - height) // 2))
        if side != self.input_size:
            canvas = canvas.resize(
                (self.input_size, self.input_size),
                Image.Resampling.BICUBIC,
            )

        array = np.asarray(canvas, dtype=np.float32)
        array = array[:, :, ::-1]
        return np.expand_dims(array, axis=0)

    def _format_tag(self, tag: str, replace_underscore: bool) -> str:
        if replace_underscore and tag not in KAOMOJI_TAGS:
            return tag.replace("_", " ")
        return tag

    def _download_image_url(self, image_url: str) -> bytes:
        parsed = urlparse(image_url)
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("image_url must use http or https")
        if not parsed.netloc:
            raise ValueError("image_url must include a host")

        request = Request(
            image_url,
            headers={"User-Agent": "wd-tagger-mcp/0.1"},
        )
        with urlopen(request, timeout=IMAGE_DOWNLOAD_TIMEOUT_SECONDS) as response:
            content_length = response.headers.get("Content-Length")
            if content_length and content_length.isdigit():
                if int(content_length) > MAX_IMAGE_DOWNLOAD_BYTES:
                    raise ValueError("image_url response is too large")

            payload = response.read(MAX_IMAGE_DOWNLOAD_BYTES + 1)
            if len(payload) > MAX_IMAGE_DOWNLOAD_BYTES:
                raise ValueError("image_url response is too large")
            return payload
