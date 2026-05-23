export type StatusTone = "safe" | "warn" | "danger" | "info";

export type NavigationItem = {
  label: string;
  href: string;
  badge?: string;
};

export const navigation: NavigationItem[] = [
  { label: "Dashboard", href: "/", badge: "Live" },
  { label: "Live Monitoring", href: "/live" },
  { label: "Node/Sector", href: "/sectors" },
  { label: "Camera", href: "/cameras" },
  { label: "Alarm Device", href: "/alarms" },
  { label: "Pelanggaran", href: "/violations" },
  { label: "Analitik", href: "/analytics" },
  { label: "Log Keamanan", href: "/logs/security" },
  { label: "User & Role", href: "/users" },
  { label: "Settings", href: "/settings" },
  { label: "Notification Log", href: "/notifications" },
];

export const stats = [
  { label: "Sektor Aktif", value: "1", note: "Prototype 1 node = 1 monitoring sector" },
  { label: "CCTV Online", value: "0/1", note: "Menunggu RTSP CCTV asli" },
  { label: "ESP32 Alarm", value: "0/1", note: "Heartbeat belum diterima" },
  { label: "Pelanggaran Hari Ini", value: "3", note: "Data dummy untuk UI skeleton" },
];

export const sectors = [
  {
    id: 1,
    name: "Sektor Prototype",
    location: "Area Demo",
    pic: "PIC Sektor",
    phone: "6280000000000",
    camera: "CCTV Prototype",
    alarm: "ESP32 Alarm Prototype",
    status: "active",
  },
];

export const cameras = [
  {
    id: 1,
    sector: "Sektor Prototype",
    name: "CCTV Prototype",
    ip: "192.168.1.10",
    relay: "/api/v1/streams/cameras/1/mjpeg",
    status: "offline",
    lastSeen: "Belum ada stream test",
  },
];

export const alarmDevices = [
  {
    id: 1,
    sector: "Sektor Prototype",
    deviceUid: "esp32-prototype-001",
    name: "ESP32 Alarm Prototype",
    cmdTopic: "pbl/sectors/1/alarm/cmd",
    statusTopic: "pbl/sectors/1/alarm/status",
    status: "offline",
    lastSeen: "Belum ada heartbeat",
  },
];

export const violations = [
  {
    id: 101,
    time: "08:12",
    sector: "Sektor Prototype",
    camera: "CCTV Prototype",
    type: "no_helmet",
    severity: "medium",
    confidence: "86%",
    alarm: "queued",
    whatsapp: "queued",
    followup: "pending",
  },
  {
    id: 102,
    time: "09:20",
    sector: "Sektor Prototype",
    camera: "CCTV Prototype",
    type: "no_vest",
    severity: "medium",
    confidence: "81%",
    alarm: "queued",
    whatsapp: "queued",
    followup: "pending",
  },
  {
    id: 103,
    time: "10:05",
    sector: "Sektor Prototype",
    camera: "CCTV Prototype",
    type: "missing_both",
    severity: "high",
    confidence: "90%",
    alarm: "queued",
    whatsapp: "queued",
    followup: "acknowledged",
  },
];

export const securityLogs = [
  { time: "08:00", actor: "admin", event: "login_success", status: "success", description: "Admin masuk dashboard" },
  { time: "08:02", actor: "system", event: "stream_test", status: "queued", description: "Test koneksi CCTV Prototype" },
  { time: "08:04", actor: "unknown_device", event: "device_auth_failure", status: "failed", description: "Token ESP32 tidak valid" },
];

export const users = [
  { name: "Super Admin", username: "admin", role: "superuser", sector: "All", status: "active" },
  { name: "Admin Developer", username: "developer", role: "admin/developer", sector: "All", status: "active" },
  { name: "PIC Sektor", username: "pic", role: "pic", sector: "Sektor Prototype", status: "active" },
  { name: "Auditor", username: "auditor", role: "auditor", sector: "Read-only", status: "active" },
];

export const notifications = [
  { id: 1, violation: "no_helmet", recipient: "PIC Sektor", phone: "6280000000000", channel: "whatsapp", status: "queued", provider: "go-whatsapp-web-multidevice" },
  { id: 2, violation: "no_vest", recipient: "PIC Sektor", phone: "6280000000000", channel: "whatsapp", status: "queued", provider: "go-whatsapp-web-multidevice" },
];

export const settings = [
  { key: "detection_confirmation_frames", value: "3", area: "Vision anti false alarm" },
  { key: "detection_safe_frames", value: "3", area: "Vision hysteresis" },
  { key: "alarm_cooldown_seconds", value: "30", area: "Alarm spam prevention" },
  { key: "PPE_MODEL_PATH", value: "models/ppe/best.pt", area: "YOLO model path" },
  { key: "GO_WHATSAPP_BASE_URL", value: "Set via .env", area: "WhatsApp provider" },
];

export const analyticsBars = [
  { label: "No Helmet", value: 46 },
  { label: "No Vest", value: 34 },
  { label: "Missing Both", value: 20 },
];

export const trendBars = [
  { label: "Sen", value: 30 },
  { label: "Sel", value: 52 },
  { label: "Rab", value: 40 },
  { label: "Kam", value: 66 },
  { label: "Jum", value: 38 },
];
