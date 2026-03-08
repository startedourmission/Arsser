"""스크래핑 결과 저장 모듈."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .scraper import ScrapedItem

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def save_json(items: list[ScrapedItem], output_dir: str | Path | None = None) -> Path:
    """결과를 JSON 파일로 저장한다."""
    out = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"scraped_{_timestamp()}.json"

    data = [asdict(item) for item in items]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def save_csv(items: list[ScrapedItem], output_dir: str | Path | None = None) -> Path:
    """결과를 CSV 파일로 저장한다."""
    out = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"scraped_{_timestamp()}.csv"

    fields = ["source", "source_type", "title", "url", "content", "scraped_at"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for item in items:
            writer.writerow(asdict(item))
    return path


def save_results(
    items: list[ScrapedItem],
    fmt: str = "json",
    output_dir: str | Path | None = None,
) -> Path:
    """지정된 포맷으로 결과를 저장한다."""
    if fmt == "csv":
        return save_csv(items, output_dir)
    return save_json(items, output_dir)
