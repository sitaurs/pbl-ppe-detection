import httpx
from datetime import datetime, timedelta, timezone
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Notification, Sector


RETRYABLE_STATUSES = {"queued", "retrying", "failed"}


def build_violation_caption(sector: Sector, violation_type: str, confidence: float | None) -> str:
    confidence_text = f"{confidence:.2f}" if confidence is not None else "n/a"
    return (
        "Pelanggaran APD terkonfirmasi\n"
        f"Sektor: {sector.name}\n"
        f"Lokasi: {sector.location or '-'}\n"
        f"Jenis: {violation_type}\n"
        f"Confidence: {confidence_text}\n"
        "Mohon PIC melakukan pengecekan dan tindak lanjut."
    )


def normalize_gowa_phone(phone: str) -> str:
    phone = phone.strip()
    if phone.endswith("@s.whatsapp.net") or phone.endswith("@g.us"):
        return phone
    normalized = phone.replace("+", "").replace(" ", "").replace("-", "")
    if normalized.startswith("0"):
        normalized = "62" + normalized[1:]
    return f"{normalized}@s.whatsapp.net"


def _gowa_headers() -> dict[str, str]:
    settings = get_settings()
    headers = {}
    if settings.go_whatsapp_token:
        headers["Authorization"] = f"Bearer {settings.go_whatsapp_token}"
    if settings.go_whatsapp_device_id:
        headers["X-Device-Id"] = settings.go_whatsapp_device_id
    return headers


def _gowa_auth() -> httpx.BasicAuth | None:
    settings = get_settings()
    if settings.go_whatsapp_username and settings.go_whatsapp_password:
        return httpx.BasicAuth(settings.go_whatsapp_username, settings.go_whatsapp_password)
    return None


def _extract_provider_id(response: httpx.Response) -> str | None:
    try:
        data = response.json()
    except ValueError:
        return None
    candidates = [
        data.get("id"),
        data.get("message_id"),
        data.get("messageId"),
        data.get("results", {}).get("id") if isinstance(data.get("results"), dict) else None,
        data.get("results", {}).get("message_id") if isinstance(data.get("results"), dict) else None,
    ]
    for candidate in candidates:
        if candidate:
            return str(candidate)
    return None


def _extract_registered_status(response: httpx.Response) -> bool | None:
    try:
        data = response.json()
    except ValueError:
        return None
    results = data.get("results")
    candidates = [
        data.get("is_registered"),
        data.get("is_on_whatsapp"),
        data.get("registered"),
        results.get("is_registered") if isinstance(results, dict) else None,
        results.get("is_on_whatsapp") if isinstance(results, dict) else None,
        results.get("registered") if isinstance(results, dict) else None,
    ]
    for candidate in candidates:
        if isinstance(candidate, bool):
            return candidate
    return None


def send_whatsapp_message(
    phone: str | None,
    message: str,
    media_path: str | None = None,
    idempotency_key: str | None = None,
) -> tuple[str, str | None, str | None]:
    settings = get_settings()
    if not phone:
        return "skipped", None, "recipient phone is empty"
    if not settings.go_whatsapp_base_url:
        return "queued", None, "GO_WHATSAPP_BASE_URL is not configured"
    if not settings.go_whatsapp_device_id:
        return "queued", None, "GO_WHATSAPP_DEVICE_ID is not configured"

    headers = _gowa_headers()
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
        headers["X-Idempotency-Key"] = idempotency_key
    auth = _gowa_auth()
    normalized_phone = normalize_gowa_phone(phone)

    try:
        if media_path:
            path = Path(media_path)
            if not path.exists() or not path.is_file():
                return "failed", None, f"media_path does not exist: {media_path}"
            url = f"{settings.go_whatsapp_base_url.rstrip('/')}/{settings.go_whatsapp_image_path.lstrip('/')}"
            with path.open("rb") as image_file:
                response = httpx.post(
                    url,
                    data={"phone": normalized_phone, "caption": message},
                    files={"image": (path.name, image_file, "image/jpeg")},
                    headers=headers,
                    auth=auth,
                    timeout=30,
                )
        else:
            url = f"{settings.go_whatsapp_base_url.rstrip('/')}/{settings.go_whatsapp_send_path.lstrip('/')}"
            response = httpx.post(
                url,
                json={"phone": normalized_phone, "message": message},
                headers={**headers, "Content-Type": "application/json"},
                auth=auth,
                timeout=10,
            )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        return "failed", None, str(exc)

    return "sent", _extract_provider_id(response), None


def set_notification_retry_state(notification: Notification, status: str, provider_id: str | None, error: str | None) -> None:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    notification.attempt_count += 1
    notification.last_attempt_at = now
    notification.provider_message_id = provider_id
    notification.last_error = error

    if status == "sent":
        notification.delivery_status = "sent"
        notification.sent_at = now
        notification.next_attempt_at = None
        return
    if status == "skipped":
        notification.delivery_status = "skipped"
        notification.next_attempt_at = None
        return
    if status == "queued":
        notification.delivery_status = "queued"
        delay = settings.go_whatsapp_retry_backoff_seconds * notification.attempt_count
        notification.next_attempt_at = now + timedelta(seconds=delay)
        return

    if notification.attempt_count >= settings.go_whatsapp_max_attempts:
        notification.delivery_status = "dead_letter"
        notification.next_attempt_at = None
        return

    notification.delivery_status = "retrying"
    delay = settings.go_whatsapp_retry_backoff_seconds * notification.attempt_count
    notification.next_attempt_at = now + timedelta(seconds=delay)


def create_whatsapp_notification(
    db: Session,
    *,
    violation_id: int,
    sector: Sector,
    caption: str,
    media_path: str | None,
) -> Notification:
    notification = Notification(
        violation_id=violation_id,
        sector_id=sector.id,
        recipient_name=sector.pic_name,
        recipient_role="pic",
        recipient_phone=sector.pic_phone,
        channel="whatsapp",
        message_caption=caption,
        media_path=media_path,
        delivery_status="queued",
    )
    db.add(notification)
    db.flush()
    retry_whatsapp_notification(notification)
    return notification


def retry_whatsapp_notification(notification: Notification) -> None:
    status, provider_id, error = send_whatsapp_message(
        notification.recipient_phone,
        notification.message_caption or "",
        notification.media_path,
        idempotency_key=f"notification-{notification.id}",
    )
    set_notification_retry_state(notification, status, provider_id, error)


def reconcile_whatsapp_notification(notification: Notification) -> tuple[bool | None, str, str | None]:
    settings = get_settings()
    if notification.channel != "whatsapp":
        return None, "skipped", "notification channel is not whatsapp"
    if not notification.recipient_phone:
        notification.last_error = "recipient phone is empty"
        return None, "skipped", notification.last_error
    if not settings.go_whatsapp_base_url or not settings.go_whatsapp_device_id:
        notification.last_error = "GOWA base URL or device id is not configured"
        return None, "queued", notification.last_error

    normalized_phone = normalize_gowa_phone(notification.recipient_phone)
    url = f"{settings.go_whatsapp_base_url.rstrip('/')}/{settings.go_whatsapp_check_path.lstrip('/')}"
    try:
        response = httpx.get(
            url,
            params={"phone": normalized_phone},
            headers=_gowa_headers(),
            auth=_gowa_auth(),
            timeout=10,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        notification.last_error = str(exc)
        return None, "failed", notification.last_error

    registered = _extract_registered_status(response)
    notification.last_error = None
    return registered, "checked", None


def process_due_whatsapp_notifications(db: Session, *, limit: int = 20) -> list[Notification]:
    now = datetime.now(timezone.utc)
    due_notifications = list(
        db.scalars(
            select(Notification)
            .where(Notification.channel == "whatsapp")
            .where(Notification.delivery_status.in_(RETRYABLE_STATUSES))
            .where((Notification.next_attempt_at.is_(None)) | (Notification.next_attempt_at <= now))
            .order_by(Notification.id)
            .limit(limit)
        ).all()
    )
    for notification in due_notifications:
        retry_whatsapp_notification(notification)
    return due_notifications
