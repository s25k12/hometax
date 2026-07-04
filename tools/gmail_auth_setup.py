"""Gmail 발송 권한을 1회만 인증받는 tool. 브라우저가 열리며 로그인 필요.

standalone 실행 (로컬 PC에서 1회만): python tools/gmail_auth_setup.py
credentials.json을 읽어서 인증 후, refresh_token 등을 .env에 자동으로 써준다.
"""
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

from env_utils import upsert_env_values

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CREDENTIALS_PATH = PROJECT_ROOT / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


if __name__ == "__main__":
    if not CREDENTIALS_PATH.exists():
        print(
            "credentials.json이 없습니다. workflows/setup_api_credentials.md의 2번 단계를 먼저 진행하세요.",
            file=sys.stderr,
        )
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
    creds = flow.run_local_server(port=0)

    upsert_env_values(
        {
            "GOOGLE_OAUTH_CLIENT_ID": creds.client_id,
            "GOOGLE_OAUTH_CLIENT_SECRET": creds.client_secret,
            "GOOGLE_OAUTH_REFRESH_TOKEN": creds.refresh_token,
        }
    )
    print("인증 완료! .env에 Gmail 발송용 토큰을 저장했습니다.", file=sys.stderr)
