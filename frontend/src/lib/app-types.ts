export type Sector = {
  id: number;
  name: string;
  location: string | null;
  pic_name: string | null;
  pic_phone: string | null;
  status: string;
  created_at: string;
};

export type Camera = {
  id: number;
  sector_id: number;
  name: string;
  ip_address: string | null;
  status: string;
  last_seen: string | null;
  created_at: string;
  stream_endpoint: string;
};

export type AlarmDevice = {
  id: number;
  sector_id: number;
  device_uid: string;
  name: string;
  mqtt_topic_cmd: string;
  mqtt_topic_status: string;
  status: string;
  last_seen: string | null;
  created_at: string;
};

export type Violation = {
  id: number;
  detection_id: number;
  sector_id: number;
  violation_type: string;
  severity: string;
  caption_text: string | null;
  status_followup: string;
  created_at: string;
};

export type Notification = {
  id: number;
  violation_id: number;
  sector_id: number;
  recipient_name: string | null;
  recipient_role: string | null;
  recipient_phone: string | null;
  channel: string;
  message_caption: string | null;
  media_path: string | null;
  delivery_status: string;
  provider_message_id: string | null;
  attempt_count: number;
  last_attempt_at: string | null;
  next_attempt_at: string | null;
  last_error: string | null;
  sent_at: string | null;
};

export type AnalyticsSummary = {
  total_sectors: number;
  total_violations: number;
  total_alarm_logs: number;
  violations_by_type: Record<string, number>;
  notifications_by_status: Record<string, number>;
};

export type UserMe = {
  id: number;
  name: string;
  username: string;
  role: string;
  status: string;
};

export type SecurityLog = {
  id: number;
  actor_type: string;
  actor_id: string | null;
  event_type: string;
  description: string;
  ip_address: string | null;
  status: string;
  created_at: string;
};

export type SystemSetting = {
  key: string;
  value: string;
  updated_at: string;
};

export type UserListItem = {
  id: number;
  name: string;
  username: string;
  role: string;
  status: string;
  sector_scope: string;
};
