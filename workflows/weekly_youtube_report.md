# 주간 세무 유튜브 트렌드 리포트 (매주 일요일 20:00 KST 자동 실행)

이 워크플로우는 세무 분야 유튜브 트렌드를 수집·분석해서 PDF 리포트를 만들고, Gmail로 발송하고, Notion에 데이터를 누적 저장하는 전체 과정입니다. 클라우드 예약 실행(schedule routine)이 매주 이 문서를 읽고 그대로 따라합니다.

모든 중간 결과물은 `.tmp/`에 저장하고, 각 단계는 이전 단계의 산출물을 입력으로 사용합니다.

## 0. 준비

```
pip install -r requirements.txt
```

`.env`에 다음 값이 모두 있는지 확인 (없으면 중단하고 사장님께 보고):
`YOUTUBE_API_KEY`, `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `GOOGLE_OAUTH_REFRESH_TOKEN`, `NOTION_TOKEN`, `NOTION_VIDEOS_DATA_SOURCE_ID`, `NOTION_REPORTS_DATA_SOURCE_ID`

(Notion은 2025년 이후 "데이터베이스 안에 데이터 소스" 구조로 바뀌어서, 행을 추가할 때는 `NOTION_VIDEOS_DB_ID`가 아니라 `NOTION_VIDEOS_DATA_SOURCE_ID`를 써야 한다. DB_ID는 URL 확인 등 참고용으로만 남겨둠.)

## 1. 채널 발굴

```
python tools/youtube_discover_channels.py
```
→ `.tmp/discovered_channels.json` 생성 (세무 키워드로 찾은 채널 목록)

## 2. 영상 수집

```
python tools/youtube_collect_videos.py
```
→ `.tmp/collected_videos.json` 생성 (최근 7일 내 업로드된 영상 상세 데이터)

수집된 영상이 5개 미만이면, `lookback_days`를 14일로 늘려서 `youtube_collect_videos.collect_recent_videos(channel_ids, lookback_days=14)`를 다시 실행 (콘텐츠가 적은 주간 대비).

## 2-1. 세무 무관 영상 걸러내기 (Agent가 직접 판단)

키워드 검색은 "절세"처럼 세금과 무관한 동음이의어(예: 절세미녀=絶世美女)나 태그가 겹치는 영상(뉴스, 일반 재테크, 건강/생활 정보 등)을 같이 데려올 수 있다. `.tmp/collected_videos.json`을 훑어보고, 제목/채널이 세무와 명백히 무관한 항목(정치 뉴스, 일반 주식시황 브리핑, 건강 정보, 드라마 클립 등)을 제거한 뒤 같은 파일에 덮어쓴다. 이후 단계(통계 계산, 차트, Notion 저장)는 모두 이 정제된 목록을 기준으로 진행한다.

## 3. 포맷/참여율 통계 계산

```
python tools/format_stats.py
```
→ `.tmp/video_stats.json` 생성 (쇼츠/롱폼 분류, 참여율, 포맷별 평균)

## 4. 주제 분석 + 이번 주 추천 주제 작성 (Agent가 직접 판단)

`.tmp/collected_videos.json`의 제목/설명을 전부 읽고, Claude가 직접 다음을 작성해서 `.tmp/analysis.json`으로 저장:

```json
{
  "week_label": "YYYY-MM-DD ~ YYYY-MM-DD",
  "topic_counts": {"주제명": 등장횟수, ...},
  "hot_topics_summary": "이번 주 트렌드를 3~5문장으로 요약",
  "recommended_topics": [
    {"title": "추천 콘텐츠 제목", "suggested_format": "쇼츠 또는 롱폼", "reason": "데이터 근거"}
  ]
}
```

- `week_label`은 실행일 기준 최근 7일 범위 (예: 이번 실행이 일요일이면 지난 월요일~오늘)
- `topic_counts`는 제목/설명에서 반복되는 세무 주제를 5~10개로 클러스터링 (예: "종합소득세 신고", "부가가치세 절세" 등 사람이 읽기 좋은 한국어 주제명)
- `recommended_topics`는 2~4개, 반드시 데이터(조회수·참여율·트렌드)에 근거한 이유를 포함

## 5. 차트 생성

```
python tools/build_charts.py
```
→ `.tmp/chart_topics.png`, `.tmp/chart_format.png` 생성

## 6. PDF 리포트 생성

```
python tools/generate_pdf_report.py
```
→ `.tmp/weekly_report.pdf` 생성

## 7. Gmail 발송

```
python tools/send_gmail_report.py
```
→ `dct0601@gmail.com`으로 PDF 첨부 이메일 발송 (수신자는 `.env`의 `GMAIL_RECIPIENT_EMAIL`로 변경 가능)

## 8. Notion 누적 저장

```
python tools/notion_upsert_videos.py
```
→ "세무 유튜브 콘텐츠" DB에 이번 주 영상 전부 추가, "주간 리포트 요약" DB에 이번 주 요약 1건 추가

## 9. 완료 보고

사장님께 다음을 요약해서 보고:
- 이번 주 수집 영상 수, 발굴 채널 수
- 핫토픽 요약 1~2문장
- 이메일 발송 성공 여부
- Notion 저장 성공 여부

## 문제가 생겼을 때

- **YouTube API 할당량 초과**: 다음 실행까지 기다려야 함 (자정 태평양시 기준 리셋). 사장님께 보고하고 이번 주는 건너뜀.
- **Gmail 발송 실패 (인증 만료 등)**: 재시도 1회. 계속 실패하면 PDF는 `.tmp/weekly_report.pdf`에 남겨두고 사장님께 수동 확인 요청.
- **Notion 저장 실패**: 몇 건까지 저장됐는지 확인 후 나머지만 재시도 (중복 저장 방지를 위해 처음부터 다시 돌리지 않음).
- **API 키/크레딧을 추가로 소모하는 재시도**는 claude.md 규칙대로 사장님께 먼저 확인 후 진행.
- **네트워크 순간 오류 (연결 타임아웃 등)**: Gmail/Notion 호출이 일시적 네트워크 문제로 실패하면, 1회 그대로 재시도해본다 (API 키 문제가 아닌 경우가 많음).
- 반복되는 문제가 발견되면, 이 문서(workflow)를 업데이트해서 같은 문제가 다시 발생하지 않도록 함.
