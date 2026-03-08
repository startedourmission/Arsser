# Arsser

[Scrapling](https://github.com/D4Vinci/Scrapling) 기반 광역 웹 스크래핑 도구. SNS와 기술 블로그를 CSV 목록으로 관리하고 한 번에 긁어온다.

## 빠른 시작

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 전체 스크래핑
python -m arsser

# 기술 블로그만
python -m arsser --type tech

# CSV 포맷으로 저장
python -m arsser -f csv
```

## 사용법

```
python -m arsser [옵션]

옵션:
  -t, --targets FILE    타겟 CSV 파일 (기본: targets.csv)
  -o, --output-dir DIR  결과 저장 디렉토리 (기본: output/)
  -f, --format {json,csv}  출력 포맷 (기본: json)
  --type {all,sns,tech}    타겟 유형 필터 (기본: all)
  --delay SECONDS       사이트 간 요청 간격 (기본: 1.0)
  --timeout SECONDS     HTTP 타임아웃 (기본: 15)
```

## 타겟 관리

`targets.csv`를 편집해서 스크래핑 대상을 추가/삭제한다.

```csv
name,url,type,selector_title,selector_content,selector_link,max_items
Hacker News,https://news.ycombinator.com,tech,.titleline > a,null,.titleline > a,30
```

| 컬럼 | 설명 |
|------|------|
| `name` | 사이트 이름 |
| `url` | 스크래핑 URL |
| `type` | `sns` 또는 `tech` |
| `selector_title` | 제목 CSS 셀렉터 |
| `selector_content` | 본문 CSS 셀렉터 (`null`이면 생략) |
| `selector_link` | 링크 CSS 셀렉터 |
| `max_items` | 최대 수집 건수 |

## 프로젝트 구조

```
Arsser/
├── arsser/
│   ├── cli.py        # CLI 엔트리포인트
│   ├── scraper.py    # Scrapling 기반 스크래퍼
│   ├── storage.py    # 결과 저장 (JSON/CSV)
│   └── targets.py    # CSV 타겟 로더
├── output/           # 스크래핑 결과 저장 디렉토리
├── targets.csv       # 스크래핑 대상 목록
└── requirements.txt
```

## 출력 예시

```json
[
  {
    "source": "Hacker News",
    "source_type": "tech",
    "title": "Show HN: ...",
    "url": "https://example.com/article",
    "content": null,
    "scraped_at": "2026-03-08T12:00:00+00:00"
  }
]
```
