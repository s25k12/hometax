# 초기 설정: API 키 발급 가이드 (1회만 하면 됨)

이 문서는 "세무 유튜브 주간 리포트" 자동화를 처음 켜기 위해, 사장님이 딱 1번만 해야 하는 작업들을 정리한 것입니다. 전부 클릭 몇 번이면 끝나고, 나머지(코드 작성, 연결)는 Claude가 합니다.

발급받은 값은 전부 프로젝트 루트의 `.env` 파일에 붙여넣으면 됩니다. `.env`는 절대 GitHub에 올라가지 않도록 이미 `.gitignore`에 등록되어 있습니다.

---

## 1. YouTube Data API 키 (무료)

세무 채널/영상 데이터를 가져오는 데 필요합니다.

1. https://console.cloud.google.com 접속 (구글 계정으로 로그인)
2. 상단의 프로젝트 선택 드롭다운 → **새 프로젝트** → 이름은 아무거나 (예: `hometax-report`) → 만들기
3. 왼쪽 메뉴 ☰ → **API 및 서비스** → **라이브러리**
4. 검색창에 `YouTube Data API v3` 입력 → 클릭 → **사용** 버튼
5. 왼쪽 메뉴 → **API 및 서비스** → **사용자 인증 정보** → 상단 **+ 사용자 인증 정보 만들기** → **API 키**
6. 생성된 키를 복사

`.env`에 추가:
```
YOUTUBE_API_KEY=여기에_복사한_키
```

---

## 2. Google OAuth 클라이언트 (Gmail 발송용)

리포트 PDF를 사장님 Gmail로 보내는 데 필요합니다. 같은 Google Cloud 프로젝트를 계속 사용합니다.

1. 위와 같은 콘솔에서 왼쪽 메뉴 → **API 및 서비스** → **라이브러리** → `Gmail API` 검색 → **사용**
2. **API 및 서비스** → **OAuth 동의 화면** → User Type은 **외부(External)** 선택 → 만들기
   - 앱 이름: 아무거나 (예: `세무 트렌드 리포트`)
   - 사용자 지원 이메일 / 개발자 연락처: `dct0601@gmail.com`
   - 나머지는 기본값으로 두고 저장 후 계속
   - "테스트 사용자" 추가 단계에서 `dct0601@gmail.com` 추가
3. **사용자 인증 정보** → **+ 사용자 인증 정보 만들기** → **OAuth 클라이언트 ID**
   - 애플리케이션 유형: **데스크톱 앱**
   - 이름: 아무거나
   - 만들기 → **JSON 다운로드** 버튼 클릭
4. 다운로드된 파일을 프로젝트 폴더로 옮기고 이름을 정확히 `credentials.json`으로 바꿔서 `c:\Users\USER\PPT제작\credentials.json`에 저장
   (이 파일도 `.gitignore`에 등록되어 있어 GitHub에 안 올라갑니다)

이 단계까지 하시면, Claude가 `credentials.json`을 이용해 브라우저로 딱 1번 로그인 인증을 진행하고 `refresh_token`을 자동으로 `.env`에 저장합니다. **여기서는 파일만 준비해두시면 됩니다.**

---

## 3. Notion Integration Token

세무 유튜브 데이터를 누적 저장할 Notion 데이터베이스를 만들고 연결하는 데 필요합니다.

1. https://www.notion.so/my-integrations 접속 (Notion 로그인 상태여야 함)
2. **+ New integration** 클릭
   - 이름: 아무거나 (예: `hometax-report`)
   - 워크스페이스 선택
   - 저장
3. 생성 후 보이는 **Internal Integration Secret** 값을 복사

`.env`에 추가:
```
NOTION_TOKEN=여기에_복사한_시크릿
```

4. Notion 앱에서 데이터베이스를 만들 **상위 페이지**를 하나 만들어주세요 (예: "세무 리포트" 라는 이름의 빈 페이지)
5. 그 페이지 오른쪽 위 **⋯** 메뉴 → **연결 추가(Add connections)** → 방금 만든 integration(`hometax-report`) 선택해서 연결
6. 그 페이지의 URL을 복사 (예: `https://www.notion.so/사용자명/페이지이름-32자리ID`) → 맨 뒤 32자리 영숫자가 페이지 ID입니다

`.env`에 추가:
```
NOTION_PARENT_PAGE_ID=여기에_32자리_페이지_ID
```

이후 Claude가 `tools/notion_setup_databases.py`를 1회 실행해서 이 페이지 밑에 데이터베이스 2개(콘텐츠 DB, 주간 리포트 요약 DB)를 자동으로 만듭니다.

---

## 체크리스트 (다 하셨으면 Claude에게 "다 했어" 라고 알려주세요)

- [ ] `.env`에 `YOUTUBE_API_KEY` 입력함
- [ ] `credentials.json`을 프로젝트 폴더에 넣어둠
- [ ] `.env`에 `NOTION_TOKEN` 입력함
- [ ] Notion에 상위 페이지 만들고 integration 연결함
- [ ] `.env`에 `NOTION_PARENT_PAGE_ID` 입력함
