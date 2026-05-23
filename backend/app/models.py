from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    sectors: Mapped[list[UserSector]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Sector(Base):
    __tablename__ = "sectors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pic_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    pic_phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user_links: Mapped[list[UserSector]] = relationship(back_populates="sector", cascade="all, delete-orphan")
    cameras: Mapped[list[Camera]] = relationship(back_populates="sector", cascade="all, delete-orphan")
    alarm_devices: Mapped[list[AlarmDevice]] = relationship(back_populates="sector", cascade="all, delete-orphan")


class UserSector(Base):
    __tablename__ = "user_sectors"
    __table_args__ = (UniqueConstraint("user_id", "sector_id", name="uq_user_sector"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"))

    user: Mapped[User] = relationship(back_populates="sectors")
    sector: Mapped[Sector] = relationship(back_populates="user_links")


class Camera(Base):
    __tablename__ = "cameras"

    id: Mapped[int] = mapped_column(primary_key=True)
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    ip_address: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    rtsp_url: Mapped[str] = mapped_column(Text)
    username: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    password_secret: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="offline")
    last_seen: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    sector: Mapped[Sector] = relationship(back_populates="cameras")


class AlarmDevice(Base):
    __tablename__ = "alarm_devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"), index=True)
    device_uid: Mapped[str] = mapped_column(String(120), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    mqtt_topic_cmd: Mapped[str] = mapped_column(String(255))
    mqtt_topic_status: Mapped[str] = mapped_column(String(255))
    credential_hash: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), default="offline")
    last_seen: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    sector: Mapped[Sector] = relationship(back_populates="alarm_devices")


class Detection(Base):
    __tablename__ = "detections"

    id: Mapped[int] = mapped_column(primary_key=True)
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"), index=True)
    camera_id: Mapped[Optional[int]] = mapped_column(ForeignKey("cameras.id", ondelete="SET NULL"), nullable=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    person_count: Mapped[int] = mapped_column(Integer, default=0)
    helmet_detected: Mapped[bool] = mapped_column(Boolean, default=False)
    vest_detected: Mapped[bool] = mapped_column(Boolean, default=False)
    status_apd: Mapped[str] = mapped_column(String(64))
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    snapshot_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    violation: Mapped[Optional[Violation]] = relationship(back_populates="detection")


class Violation(Base):
    __tablename__ = "violations"

    id: Mapped[int] = mapped_column(primary_key=True)
    detection_id: Mapped[int] = mapped_column(ForeignKey("detections.id", ondelete="CASCADE"))
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"), index=True)
    violation_type: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(32))
    caption_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status_followup: Mapped[str] = mapped_column(String(32), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    detection: Mapped[Detection] = relationship(back_populates="violation")
    notifications: Mapped[list[Notification]] = relationship(back_populates="violation", cascade="all, delete-orphan")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    violation_id: Mapped[int] = mapped_column(ForeignKey("violations.id", ondelete="CASCADE"))
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"), index=True)
    recipient_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    recipient_role: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    recipient_phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    channel: Mapped[str] = mapped_column(String(32), default="whatsapp")
    message_caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    media_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    delivery_status: Mapped[str] = mapped_column(String(32), default="queued")
    provider_message_id: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    last_attempt_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    next_attempt_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    violation: Mapped[Violation] = relationship(back_populates="notifications")


class AlarmLog(Base):
    __tablename__ = "alarm_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"), index=True)
    alarm_device_id: Mapped[Optional[int]] = mapped_column(ForeignKey("alarm_devices.id", ondelete="SET NULL"), nullable=True)
    violation_id: Mapped[Optional[int]] = mapped_column(ForeignKey("violations.id", ondelete="CASCADE"), nullable=True)
    state: Mapped[str] = mapped_column(String(32))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class SecurityLog(Base):
    __tablename__ = "security_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor_type: Mapped[str] = mapped_column(String(32))
    actor_id: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    event_type: Mapped[str] = mapped_column(String(64), index=True)
    description: Mapped[str] = mapped_column(Text)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String(120), primary_key=True)
    value: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AnalyticsDaily(Base):
    __tablename__ = "analytics_daily"
    __table_args__ = (UniqueConstraint("sector_id", "date", name="uq_analytics_daily_sector_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectors.id", ondelete="CASCADE"))
    date: Mapped[date] = mapped_column(Date)
    total_violations: Mapped[int] = mapped_column(Integer, default=0)
    no_helmet_count: Mapped[int] = mapped_column(Integer, default=0)
    no_vest_count: Mapped[int] = mapped_column(Integer, default=0)
    severe_count: Mapped[int] = mapped_column(Integer, default=0)
    notifications_sent: Mapped[int] = mapped_column(Integer, default=0)
