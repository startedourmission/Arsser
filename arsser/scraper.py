"""Scrapling 기반 핵심 스크래퍼."""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

from scrapling.fetchers import Fetcher

from .targets import Target


@dataclass
class ScrapedItem:
    source: str
    source_type: str
    title: str
    url: str
    content: str | None = None
    scraped_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def _resolve_href(base_url: str, href: str) -> str:
    """상대 URL을 절대 URL로 변환."""
    if href.startswith(("http://", "https://")):
        return href
    if href.startswith("//"):
        return "https:" + href
    if href.startswith("/"):
        from urllib.parse import urlparse
        parsed = urlparse(base_url)
        return f"{parsed.scheme}://{parsed.netloc}{href}"
    return base_url.rstrip("/") + "/" + href


def scrape_target(target: Target, *, timeout: int = 15) -> list[ScrapedItem]:
    """단일 타겟 사이트를 스크래핑한다."""
    items: list[ScrapedItem] = []

    try:
        page = Fetcher.get(target.url, stealthy_headers=True, timeout=timeout)
    except Exception as e:
        print(f"  [ERROR] {target.name}: 페이지 요청 실패 - {e}")
        return items

    # 제목 요소들 추출
    title_elements = page.css(target.selector_title)
    if not title_elements:
        print(f"  [WARN] {target.name}: 제목 요소를 찾을 수 없음 (selector: {target.selector_title})")
        return items

    # 링크 요소들 추출 (제목과 다를 경우)
    if target.selector_link != target.selector_title:
        link_elements = page.css(target.selector_link)
    else:
        link_elements = title_elements

    # 콘텐츠 요소들 추출 (있는 경우)
    content_elements = None
    if target.selector_content:
        content_elements = page.css(target.selector_content)

    count = min(len(title_elements), target.max_items)
    for i in range(count):
        title_el = title_elements[i]
        title_text = title_el.text.strip() if title_el.text else ""
        if not title_text:
            continue

        # 링크 추출
        href = ""
        if i < len(link_elements):
            link_el = link_elements[i]
            href = link_el.attrib.get("href", "")
        if not href and title_el.attrib.get("href"):
            href = title_el.attrib.get("href", "")
        href = _resolve_href(target.url, href) if href else target.url

        # 콘텐츠 추출
        content_text = None
        if content_elements and i < len(content_elements):
            content_text = content_elements[i].text.strip() if content_elements[i].text else None

        items.append(
            ScrapedItem(
                source=target.name,
                source_type=target.type,
                title=title_text,
                url=href,
                content=content_text,
            )
        )

    return items


def scrape_all(targets: list[Target], *, delay: float = 1.0, timeout: int = 15) -> list[ScrapedItem]:
    """모든 타겟을 순차적으로 스크래핑한다."""
    all_items: list[ScrapedItem] = []

    for i, target in enumerate(targets):
        print(f"[{i + 1}/{len(targets)}] {target.name} ({target.url})")
        items = scrape_target(target, timeout=timeout)
        all_items.extend(items)
        print(f"  -> {len(items)}건 수집")

        if i < len(targets) - 1:
            time.sleep(delay)

    return all_items
