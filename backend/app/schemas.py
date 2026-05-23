from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    id: int
    name: str
    username: str
    role: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class UserListOut(BaseModel):
    id: int
    name: str
    username: str
    role: str
    status: str
    sector_scope: str

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    name: str
    username: str
    password: str = Field(min_length=8)
    role: str
    status: str = "active"
    sector_ids: list[int] = Field(default_factory=list)


class UserUpdate(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = Field(default=None, min_length=8)
    role: Optional[str] = None
    status: Optional[str] = None
    sector_ids: Optional[list[int]] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class SectorCreate(BaseModel):
    name: str
    location: Optional[str] = None
    pic_name: Optional[str] = None
    pic_phone: Optional[str] = None
    status: str = "active"


class SectorOut(SectorCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CameraCreate(BaseModel):
    sector_id: int
    name: str
    ip_address: Optional[str] = None
    rtsp_url: str
    username: Optional[str] = None
    password_secret: Optional[str] = None
    status: str = "offline"


class CameraOut(BaseModel):
    id: int
    sector_id: int
    name: str
    ip_address: Optional[str]
    status: str
    last_seen: Optional[datetime]
    created_at: datetime
    stream_endpoint: str

    model_config = ConfigDict(from_attributes=True)


class AlarmDeviceCreate(BaseModel):
    sector_id: int
    device_uid: str
    name: str
    credential: str
    mqtt_topic_cmd: Optional[str] = None
    mqtt_topic_status: Optional[str] = None
    status: str = "offline"


class AlarmDeviceOut(BaseModel):
    id: int
    sector_id: int
    device_uid: str
    name: str
    mqtt_topic_cmd: str
    mqtt_topic_status: str
    status: str
    last_seen: Optional[datetime]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlarmHeartbeatIn(BaseModel):
    device_uid: str
    credential: str
    status: str = "online"


class DetectionIn(BaseModel):
    sector_id: int
    camera_id: Optional[int] = None
    person_count: int = 0
    helmet_detected: bool = False
    vest_detected: bool = False
    status_apd: str
    confidence: Optional[float] = Field(default=None, ge=0, le=1)
    snapshot_path: Optional[str] = None
    confirmed_violation: bool = False


class DetectionOut(BaseModel):
    id: int
    sector_id: int
    camera_id: Optional[int]
    detected_at: datetime
    person_count: int
    helmet_detected: bool
    vest_detected: bool
    status_apd: str
    confidence: Optional[float]
    snapshot_path: Optional[str]

    model_config = ConfigDict(from_attributes=True)


class ViolationOut(BaseModel):
    id: int
    detection_id: int
    sector_id: int
    violation_type: str
    severity: str
    caption_text: Optional[str]
    status_followup: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ViolationFollowupUpdate(BaseModel):
    status_followup: str


class NotificationOut(BaseModel):
    id: int
    violation_id: int
    sector_id: int
    recipient_name: Optional[str]
    recipient_role: Optional[str]
    recipient_phone: Optional[str]
    channel: str
    message_caption: Optional[str]
    media_path: Optional[str]
    delivery_status: str
    provider_message_id: Optional[str]
    attempt_count: int
    last_attempt_at: Optional[datetime]
    next_attempt_at: Optional[datetime]
    last_error: Optional[str]
    sent_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class NotificationReconcileOut(BaseModel):
    notification: NotificationOut
    recipient_registered: Optional[bool]
    provider_status: str
    detail: Optional[str] = None


class WorkerDetectionResponse(BaseModel):
    detection: DetectionOut
    violation: Optional[ViolationOut]
    notification: Optional[NotificationOut]
    alarm_command_queued: bool


class SecurityLogOut(BaseModel):
    id: int
    actor_type: str
    actor_id: Optional[str]
    event_type: str
    description: str
    ip_address: Optional[str]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SystemSettingOut(BaseModel):
    key: str
    value: str
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SystemSettingUpsert(BaseModel):
    value: str
