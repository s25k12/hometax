"""YouTube Data API v3 클라이언트 헬퍼.

다른 tools(youtube_discover_channels.py, youtube_collect_videos.py)가
import해서 사용함. 단독 실행 대상 아님.
"""
import os

from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()


def get_youtube_client():
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "YOUTUBE_API_KEY가 .env에 없습니다. workflows/setup_api_credentials.md를 참고하세요."
        )
    return build("youtube", "v3", developerKey=api_key, cache_discovery=False)


def parse_iso8601_duration(duration: str) -> int:
    """'PT12M34S' 같은 ISO8601 duration을 초 단위 정수로 변환."""
    import re

    match = re.match(
        r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration
    )
    if not match:
        return 0
    days, hours, minutes, seconds = (int(g) if g else 0 for g in match.groups())
    return days * 86400 + hours * 3600 + minutes * 60 + seconds
