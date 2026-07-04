"""`.env` 파일에 key=value를 갱신/추가하는 공용 헬퍼.

gmail_auth_setup.py, notion_setup_databases.py 등 1회성 설정 tool들이 공유.
"""
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def upsert_env_values(values: dict, env_path: Path = ENV_PATH):
    """기존 .env 내용을 유지하면서 지정된 key=value만 갱신/추가."""
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    keys_written = set()
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if "=" in stripped and not stripped.startswith("#"):
            key = stripped.split("=", 1)[0]
            if key in values:
                new_lines.append(f"{key}={values[key]}")
                keys_written.add(key)
                continue
        new_lines.append(line)
    for key, value in values.items():
        if key not in keys_written:
            new_lines.append(f"{key}={value}")
    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
