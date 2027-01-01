"""테스트는 글을 쓰고 지운다. .env 의 실제 DB 대신 늘 임시 SQLite 를 쓰고, Redis 에도 연결하지 않는다.

main 을 불러오기 전에 정해야 하므로 여기에 둔다. load_dotenv 는 이미 있는 환경변수를 덮어쓰지 않는다.
"""
import os
import tempfile
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(tempfile.mkdtemp()) / "test.db")
for name in ("REDIS_CACHE_URL", "CELERY_BROKER_URL", "CELERY_RESULT_BACKEND"):
    os.environ[name] = "redis://127.0.0.1:1/0"     # 아무도 듣지 않는 포트
