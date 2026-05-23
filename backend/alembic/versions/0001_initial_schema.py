"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-05-18
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("username", sa.String(length=80), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("username"),
    )
    op.create_index("ix_users_username", "users", ["username"])

    op.create_table(
        "sectors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("pic_name", sa.String(length=120), nullable=True),
        sa.Column("pic_phone", sa.String(length=40), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "system_settings",
        sa.Column("key", sa.String(length=120), primary_key=True),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "user_sectors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.UniqueConstraint("user_id", "sector_id", name="uq_user_sector"),
    )

    op.create_table(
        "cameras",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("ip_address", sa.String(length=80), nullable=True),
        sa.Column("rtsp_url", sa.Text(), nullable=False),
        sa.Column("username", sa.String(length=120), nullable=True),
        sa.Column("password_secret", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="offline"),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_cameras_sector_id", "cameras", ["sector_id"])

    op.create_table(
        "alarm_devices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("device_uid", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("mqtt_topic_cmd", sa.String(length=255), nullable=False),
        sa.Column("mqtt_topic_status", sa.String(length=255), nullable=False),
        sa.Column("credential_hash", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="offline"),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("device_uid"),
    )
    op.create_index("ix_alarm_devices_sector_id", "alarm_devices", ["sector_id"])

    op.create_table(
        "detections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("camera_id", sa.Integer(), sa.ForeignKey("cameras.id", ondelete="SET NULL"), nullable=True),
        sa.Column("detected_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("person_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("helmet_detected", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("vest_detected", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("status_apd", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("snapshot_path", sa.String(length=500), nullable=True),
    )
    op.create_index("ix_detections_sector_time", "detections", ["sector_id", "detected_at"])

    op.create_table(
        "violations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("detection_id", sa.Integer(), sa.ForeignKey("detections.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("violation_type", sa.String(length=64), nullable=False),
        sa.Column("severity", sa.String(length=32), nullable=False),
        sa.Column("caption_text", sa.Text(), nullable=True),
        sa.Column("status_followup", sa.String(length=32), nullable=False, server_default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_violations_sector_time", "violations", ["sector_id", "created_at"])

    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("violation_id", sa.Integer(), sa.ForeignKey("violations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recipient_name", sa.String(length=120), nullable=True),
        sa.Column("recipient_role", sa.String(length=32), nullable=True),
        sa.Column("recipient_phone", sa.String(length=40), nullable=True),
        sa.Column("channel", sa.String(length=32), nullable=False, server_default="whatsapp"),
        sa.Column("message_caption", sa.Text(), nullable=True),
        sa.Column("media_path", sa.String(length=500), nullable=True),
        sa.Column("delivery_status", sa.String(length=32), nullable=False, server_default="queued"),
        sa.Column("provider_message_id", sa.String(length=120), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_notifications_sector", "notifications", ["sector_id"])

    op.create_table(
        "alarm_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("alarm_device_id", sa.Integer(), sa.ForeignKey("alarm_devices.id", ondelete="SET NULL"), nullable=True),
        sa.Column("violation_id", sa.Integer(), sa.ForeignKey("violations.id", ondelete="CASCADE"), nullable=True),
        sa.Column("state", sa.String(length=32), nullable=False),
        sa.Column("start_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
    )

    op.create_table(
        "security_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("actor_type", sa.String(length=32), nullable=False),
        sa.Column("actor_id", sa.String(length=120), nullable=True),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_security_logs_event_time", "security_logs", ["event_type", "created_at"])

    op.create_table(
        "analytics_daily",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("total_violations", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("no_helmet_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("no_vest_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("severe_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("notifications_sent", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("sector_id", "date", name="uq_analytics_daily_sector_date"),
    )


def downgrade() -> None:
    op.drop_table("analytics_daily")
    op.drop_index("ix_security_logs_event_time", table_name="security_logs")
    op.drop_table("security_logs")
    op.drop_table("alarm_logs")
    op.drop_index("ix_notifications_sector", table_name="notifications")
    op.drop_table("notifications")
    op.drop_index("ix_violations_sector_time", table_name="violations")
    op.drop_table("violations")
    op.drop_index("ix_detections_sector_time", table_name="detections")
    op.drop_table("detections")
    op.drop_index("ix_alarm_devices_sector_id", table_name="alarm_devices")
    op.drop_table("alarm_devices")
    op.drop_index("ix_cameras_sector_id", table_name="cameras")
    op.drop_table("cameras")
    op.drop_table("user_sectors")
    op.drop_table("system_settings")
    op.drop_table("sectors")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")
