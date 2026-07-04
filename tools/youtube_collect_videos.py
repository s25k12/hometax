"""발굴된 채널들의 최근 인기 영상 데이터를 수집하는 tool.

standalone 실행: python tools/youtube_collect_videos.py
입력: .tmp/discovered_channels.json (youtube_discover_channels.py 결과물)
출력: .tmp/collected_videos.json
"""
import json
import sys
from pathlib import Path

from youtube_client import get_youtube_client, parse_iso8601_duration

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

TMP_DIR = Path(__file__).resolve().parent.parent / ".tmp"


def collect_recent_videos(channel_ids, lookback_days=7, max_per_channel=15):
    from datetime import datetime, timedelta, timezone

    youtube = get_youtube_client()
    cutoff = datetime.now(timezone.utc) - timedelta(days=lookback_days)

    video_ids = []
    video_channel_map = {}

    # channels.list: 채널당 업로드 재생목록 ID 조회 (최대 50개씩 배치)
    for batch_start in range(0, len(channel_ids), 50):
        batch = channel_ids[batch_start : batch_start + 50]
        resp = youtube.channels().list(part="contentDetails,snippet", id=",".join(batch)).execute()
        for item in resp.get("items", []):
            uploads_playlist = item["contentDetails"]["relatedPlaylists"]["uploads"]
            channel_title = item["snippet"]["title"]

            playlist_resp = (
                youtube.playlistItems()
                .list(part="contentDetails", playlistId=uploads_playlist, maxResults=max_per_channel)
                .execute()
            )
            for pitem in playlist_resp.get("items", []):
                published_at = pitem["contentDetails"].get("videoPublishedAt")
                if not published_at:
                    continue
                published_dt = datetime.strptime(published_at, "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=timezone.utc
                )
                if published_dt < cutoff:
                    continue
                vid = pitem["contentDetails"]["videoId"]
                video_ids.append(vid)
                video_channel_map[vid] = channel_title

    # videos.list: 영상 상세 통계 조회 (최대 50개씩 배치)
    videos = []
    for batch_start in range(0, len(video_ids), 50):
        batch = video_ids[batch_start : batch_start + 50]
        resp = youtube.videos().list(part="snippet,statistics,contentDetails", id=",".join(batch)).execute()
        for item in resp.get("items", []):
            stats = item.get("statistics", {})
            videos.append(
                {
                    "video_id": item["id"],
                    "title": item["snippet"]["title"],
                    "description": item["snippet"].get("description", ""),
                    "channel_title": video_channel_map.get(item["id"], item["snippet"]["channelTitle"]),
                    "channel_id": item["snippet"]["channelId"],
                    "published_at": item["snippet"]["publishedAt"],
                    "view_count": int(stats.get("viewCount", 0)),
                    "like_count": int(stats.get("likeCount", 0)),
                    "comment_count": int(stats.get("commentCount", 0)),
                    "duration_seconds": parse_iso8601_duration(item["contentDetails"]["duration"]),
                    "url": f"https://www.youtube.com/watch?v={item['id']}",
                }
            )

    return videos


if __name__ == "__main__":
    channels_path = TMP_DIR / "discovered_channels.json"
    if not channels_path.exists():
        print("먼저 python tools/youtube_discover_channels.py 를 실행하세요.", file=sys.stderr)
        sys.exit(1)

    channels = json.loads(channels_path.read_text(encoding="utf-8"))
    channel_ids = [c["channel_id"] for c in channels]

    result = collect_recent_videos(channel_ids)
    out_path = TMP_DIR / "collected_videos.json"
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(result)}개 영상 수집 -> {out_path}", file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, indent=2))
