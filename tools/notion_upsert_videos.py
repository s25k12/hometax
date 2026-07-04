"""수집/분석 데이터를 Notion 데이터베이스에 누적 저장하는 tool.

standalone 실행: python tools/notion_upsert_videos.py
입력: .tmp/video_stats.json, .tmp/analysis.json
"""
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv
from notion_client import Client

load_dotenv()

TMP_DIR = Path(__file__).resolve().parent.parent / ".tmp"


def _get_client() -> Client:
    token = os.environ.get("NOTION_TOKEN")
    if not token:
        raise RuntimeError(".env에 NOTION_TOKEN이 없습니다.")
    return Client(auth=token)


def insert_video_row(client: Client, videos_data_source_id: str, video: dict, week_label: str):
    client.pages.create(
        parent={"type": "data_source_id", "data_source_id": videos_data_source_id},
        properties={
            "영상제목": {"title": [{"text": {"content": video["title"][:2000]}}]},
            "채널명": {"rich_text": [{"text": {"content": video.get("channel_title", "")}}]},
            "조회수": {"number": video.get("view_count", 0)},
            "좋아요수": {"number": video.get("like_count", 0)},
            "댓글수": {"number": video.get("comment_count", 0)},
            "참여율": {"number": video.get("engagement_rate", 0)},
            "게시일": {"date": {"start": video.get("published_at", "")[:10]}} if video.get("published_at") else None,
            "영상길이초": {"number": video.get("duration_seconds", 0)},
            "포맷": {"select": {"name": "쇼츠" if video.get("format") == "shorts" else "롱폼"}},
            "수집주차": {"rich_text": [{"text": {"content": week_label}}]},
            "원본링크": {"url": video.get("url")},
        },
    )


def insert_weekly_report_row(client: Client, reports_data_source_id: str, analysis: dict, format_summary: dict, video_count: int, sent: bool):
    client.pages.create(
        parent={"type": "data_source_id", "data_source_id": reports_data_source_id},
        properties={
            "제목": {"title": [{"text": {"content": f"세무 유튜브 주간 리포트 {analysis.get('week_label', '')}"}}]},
            "주차": {"rich_text": [{"text": {"content": analysis.get("week_label", "")}}]},
            "추천주제": {
                "rich_text": [
                    {
                        "text": {
                            "content": "; ".join(
                                t.get("title", "") for t in analysis.get("recommended_topics", [])
                            )
                        }
                    }
                ]
            },
            "핫토픽요약": {"rich_text": [{"text": {"content": analysis.get("hot_topics_summary", "")[:2000]}}]},
            "쇼츠평균참여율": {"number": format_summary.get("shorts", {}).get("avg_engagement_rate", 0)},
            "롱폼평균참여율": {"number": format_summary.get("longform", {}).get("avg_engagement_rate", 0)},
            "수집영상수": {"number": video_count},
            "발송여부": {"checkbox": sent},
        },
    )


if __name__ == "__main__":
    stats_path = TMP_DIR / "video_stats.json"
    analysis_path = TMP_DIR / "analysis.json"
    if not stats_path.exists() or not analysis_path.exists():
        print("먼저 video_stats.json과 analysis.json을 준비하세요.", file=sys.stderr)
        sys.exit(1)

    videos_data_source_id = os.environ.get("NOTION_VIDEOS_DATA_SOURCE_ID")
    reports_data_source_id = os.environ.get("NOTION_REPORTS_DATA_SOURCE_ID")
    if not videos_data_source_id or not reports_data_source_id:
        print(
            ".env에 NOTION_VIDEOS_DATA_SOURCE_ID, NOTION_REPORTS_DATA_SOURCE_ID가 없습니다. "
            "먼저 python tools/notion_setup_databases.py 를 실행하세요.",
            file=sys.stderr,
        )
        sys.exit(1)

    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    week_label = analysis.get("week_label", "")

    client = _get_client()
    for video in stats.get("videos", []):
        insert_video_row(client, videos_data_source_id, video, week_label)

    insert_weekly_report_row(
        client,
        reports_data_source_id,
        analysis,
        stats.get("format_summary", {}),
        len(stats.get("videos", [])),
        sent=True,
    )
    print(f"Notion에 영상 {len(stats.get('videos', []))}건 + 주간 요약 1건 저장 완료", file=sys.stderr)
