"""수집된 영상 데이터에 포맷(쇼츠/롱폼) 분류와 참여율을 계산하는 tool.

standalone 실행: python tools/format_stats.py
입력: .tmp/collected_videos.json
출력: .tmp/video_stats.json (영상별 통계 + 포맷별 집계)
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

TMP_DIR = Path(__file__).resolve().parent.parent / ".tmp"

SHORTS_MAX_SECONDS = 60


def engagement_rate(video: dict) -> float:
    views = video.get("view_count", 0)
    if views == 0:
        return 0.0
    return round((video.get("like_count", 0) + video.get("comment_count", 0)) / views, 5)


def compute_video_stats(videos: list) -> dict:
    """영상별 포맷/참여율을 채우고, 포맷별 집계를 함께 반환."""
    enriched = []
    for v in videos:
        v = dict(v)
        v["format"] = "shorts" if v.get("duration_seconds", 0) <= SHORTS_MAX_SECONDS else "longform"
        v["engagement_rate"] = engagement_rate(v)
        enriched.append(v)

    enriched.sort(key=lambda v: v["view_count"], reverse=True)

    summary = {}
    for fmt in ("shorts", "longform"):
        group = [v for v in enriched if v["format"] == fmt]
        summary[fmt] = {
            "count": len(group),
            "avg_view_count": round(sum(v["view_count"] for v in group) / len(group), 1) if group else 0,
            "avg_engagement_rate": round(sum(v["engagement_rate"] for v in group) / len(group), 5)
            if group
            else 0,
        }

    return {"videos": enriched, "format_summary": summary}


if __name__ == "__main__":
    videos_path = TMP_DIR / "collected_videos.json"
    if not videos_path.exists():
        print("먼저 python tools/youtube_collect_videos.py 를 실행하세요.", file=sys.stderr)
        sys.exit(1)

    videos = json.loads(videos_path.read_text(encoding="utf-8"))
    result = compute_video_stats(videos)

    out_path = TMP_DIR / "video_stats.json"
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"영상 {len(result['videos'])}개 통계 계산 완료 -> {out_path}",
        file=sys.stderr,
    )
    print(json.dumps(result["format_summary"], ensure_ascii=False, indent=2))
