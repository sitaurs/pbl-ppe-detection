import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["GO_WHATSAPP_BASE_URL"] = ""
os.environ["WORKER_API_KEY"] = "test-worker-key"
os.environ["BOOTSTRAP_ADMIN_PASSWORD"] = "admin123"
os.environ["BOOTSTRAP_DEVELOPER_PASSWORD"] = "developer123"
os.environ["BOOTSTRAP_PIC_PASSWORD"] = "pic123"
os.environ["BOOTSTRAP_AUDITOR_PASSWORD"] = "auditor123"
os.environ["BOOTSTRAP_DEVICE_CREDENTIAL"] = "esp32-prototype-token"
os.environ["SEED_DEMO_ASSETS"] = "true"

from app.core.config import get_settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.seed import seed_database  # noqa: E402
from app.db.session import clear_database_caches, get_db, get_engine, get_sessionmaker  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture()
def client() -> TestClient:
    get_settings.cache_clear()
    clear_database_caches()
    engine = get_engine()
    Base.metadata.create_all(engine)
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        seed_database(db)

    app = create_app()

    def override_get_db():
        db = sessionmaker()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(engine)
    clear_database_caches()
    get_settings.cache_clear()
