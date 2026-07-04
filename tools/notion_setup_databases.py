"""Notion에 데이터베이스 2개를 처음 1번만 만드는 tool.

standalone 실행 (최초 1회만): python tools/notion_setup_databases.py
NOTION_PARENT_PAGE_ID 밑에 "세무 유튜브 콘텐츠" DB와 "주간 리포트 요약" DB를 생성하고
생성된 DB ID를 .env에 자동으로 저장한다.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv
from notion_client import Client

from env_utils import upsert_env_values

load_dotenv()

VIDEOS_DB_PROPERTIES = {
    "영상제목": {"title": {}},
    "채널명": {"rich_text": {}},
    "조회수": {"number": {}},
    "좋아요수": {"number": {}},
    "댓글수": {"number": {}},
    "참여율": {"number": {"format": "percent"}},
    "게시일": {"date": {}},
    "영상길이초": {"number": {}},
    "포맷": {"select": {"options": [{"name": "쇼츠"}, {"name": "롱폼"}]}},
    "수집주차": {"rich_text": {}},
    "원본링크": {"url": {}},
}

REPORTS_DB_PROPERTIES = {
    "제목": {"title": {}},
    "주차": {"rich_text": {}},
    "추천주제": {"rich_text": {}},
    "핫토픽요약": {"rich_text": {}},
    "쇼츠평균참여율": {"number": {"format": "percent"}},
    "롱폼평균참여율": {"number": {"format": "percent"}},
    "수집영상수": {"number": {}},
    "발송여부": {"checkbox": {}},
}


def create_database(client: Client, parent_page_id: str, title: str, properties: dict) -> tuple[str, str]:
    """DB를 만들고 (database_id, data_source_id)를 반환.

    Notion API가 데이터베이스당 여러 data source를 가질 수 있는 구조로 바뀌어서,
    페이지(행)를 추가할 때는 database_id가 아니라 data_source_id를 parent로 써야 한다.
    """
    result = client.databases.create(
        parent={"type": "page_id", "page_id": parent_page_id},
        title=[{"type": "text", "text": {"content": title}}],
        initial_data_source={"properties": properties},
    )
    data_source_id = result["data_sources"][0]["id"]
    return result["id"], data_source_id


if __name__ == "__main__":
    token = os.environ.get("NOTION_TOKEN")
    parent_page_id = os.environ.get("NOTION_PARENT_PAGE_ID")
    if not token or not parent_page_id:
        print(
            ".env에 NOTION_TOKEN, NOTION_PARENT_PAGE_ID가 필요합니다. "
            "workflows/setup_api_credentials.md의 3번 단계를 먼저 진행하세요.",
            file=sys.stderr,
        )
        sys.exit(1)

    client = Client(auth=token)
    videos_db_id, videos_data_source_id = create_database(client, parent_page_id, "세무 유튜브 콘텐츠", VIDEOS_DB_PROPERTIES)
    reports_db_id, reports_data_source_id = create_database(client, parent_page_id, "주간 리포트 요약", REPORTS_DB_PROPERTIES)

    upsert_env_values(
        {
            "NOTION_VIDEOS_DB_ID": videos_db_id,
            "NOTION_REPORTS_DB_ID": reports_db_id,
            "NOTION_VIDEOS_DATA_SOURCE_ID": videos_data_source_id,
            "NOTION_REPORTS_DATA_SOURCE_ID": reports_data_source_id,
        }
    )
    print(f"데이터베이스 생성 완료. videos_db={videos_db_id}, reports_db={reports_db_id}", file=sys.stderr)
