"""세무 관련 키워드로 상위 유튜브 채널을 자동 발굴하는 tool.

standalone 실행: python tools/youtube_discover_channels.py
"""
import json
import sys
from pathlib import Path

from youtube_client import get_youtube_client

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_KEYWORDS = [
    "종합소득세 신고",
    "부가가치세 신고",
    "연말정산 환급",
    "증여세 절세",
    "상속세 절세",
    "세무사 상담",
    "절세 방법",
    "홈택스 신고",
]


def discover_channels(keywords=None, max_per_keyword=5, lookback_days=14):
    """키워드별로 최근 인기 영상을 검색해서 채널을 발굴.

    Returns: list of {"channel_id": str, "channel_title": str, "found_by": str}
    """
    from datetime import datetime, timedelta, timezone

    keywords = keywords or DEFAULT_KEYWORDS
    youtube = get_youtube_client()
    published_after = (
        datetime.now(timezone.utc) - timedelta(days=lookback_days)
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    channels = {}
    for keyword in keywords:
        response = (
            youtube.search()
            .list(
                q=keyword,
                type="video",
                part="snippet",
                order="viewCount",
                publishedAfter=published_after,
                maxResults=max_per_keyword,
                regionCode="KR",
                relevanceLanguage="ko",
            )
            .execute()
        )
        for item in response.get("items", []):
            channel_id = item["snippet"]["channelId"]
            if channel_id not in channels:
                channels[channel_id] = {
                    "channel_id": channel_id,
                    "channel_title": item["snippet"]["channelTitle"],
                    "found_by": keyword,
                }

    return list(channels.values())


if __name__ == "__main__":
    result = discover_channels()
    out_path = Path(__file__).resolve().parent.parent / ".tmp" / "discovered_channels.json"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(result)}개 채널 발굴 -> {out_path}", file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, indent=2))
