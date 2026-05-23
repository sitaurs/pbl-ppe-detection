from app.core.config import get_settings
from app.db.session import get_sessionmaker
from app.services.worker_runtime import WorkerRuntime


def main() -> None:
    settings = get_settings()
    runtime = WorkerRuntime(get_sessionmaker(), settings=settings)
    print("Detection worker runtime started")
    print(f"PPE model path: {settings.ppe_model_path}")
    print("Worker polls active cameras from database and updates in-memory MJPEG frames.")
    runtime.serve_forever()


if __name__ == "__main__":
    main()
