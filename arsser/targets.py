"""CSV 타겟 목록 로더."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Target:
    name: str
    url: str
    type: str  # "sns" | "tech"
    selector_title: str
    selector_content: str | None
    selector_link: str
    max_items: int


def load_targets(csv_path: str | Path) -> list[Target]:
    """CSV 파일에서 스크래핑 타겟 목록을 읽어온다."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"타겟 CSV를 찾을 수 없습니다: {path}")

    targets: list[Target] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            content_sel = row.get("selector_content", "").strip()
            targets.append(
                Target(
                    name=row["name"].strip(),
                    url=row["url"].strip(),
                    type=row["type"].strip(),
                    selector_title=row["selector_title"].strip(),
                    selector_content=content_sel if content_sel and content_sel != "null" else None,
                    selector_link=row["selector_link"].strip(),
                    max_items=int(row.get("max_items", 20)),
                )
            )
    return targets
