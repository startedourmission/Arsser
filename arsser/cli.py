"""Arsser CLI 엔트리포인트."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .scraper import scrape_all
from .storage import save_results
from .targets import load_targets

DEFAULT_TARGETS = Path(__file__).resolve().parent.parent / "targets.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="arsser",
        description="광역 웹 스크래핑 도구 - SNS & 기술 블로그 수집기",
    )
    parser.add_argument(
        "-t", "--targets",
        default=str(DEFAULT_TARGETS),
        help="스크래핑 타겟 CSV 파일 경로 (기본: targets.csv)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        default=None,
        help="결과 저장 디렉토리 (기본: output/)",
    )
    parser.add_argument(
        "-f", "--format",
        choices=["json", "csv"],
        default="json",
        help="출력 포맷 (기본: json)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="사이트 간 요청 간격 초 (기본: 1.0)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=15,
        help="HTTP 요청 타임아웃 초 (기본: 15)",
    )
    parser.add_argument(
        "--type",
        choices=["all", "sns", "tech"],
        default="all",
        help="스크래핑할 타겟 유형 필터 (기본: all)",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    # 타겟 로드
    targets = load_targets(args.targets)
    if not targets:
        print("타겟이 없습니다. targets.csv를 확인하세요.")
        sys.exit(1)

    # 유형 필터
    if args.type != "all":
        targets = [t for t in targets if t.type == args.type]
        if not targets:
            print(f"'{args.type}' 유형의 타겟이 없습니다.")
            sys.exit(1)

    print(f"=== Arsser 스크래핑 시작 ({len(targets)}개 사이트) ===\n")

    # 스크래핑 실행
    items = scrape_all(targets, delay=args.delay, timeout=args.timeout)

    if not items:
        print("\n수집된 항목이 없습니다.")
        sys.exit(0)

    # 결과 저장
    output_path = save_results(items, fmt=args.format, output_dir=args.output_dir)
    print(f"\n=== 완료: {len(items)}건 수집 -> {output_path} ===")


if __name__ == "__main__":
    main()
