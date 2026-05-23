# Backend Flow Review

## App Entry
- `backend/app/main.py`
- Status: usable foundation
- Notes: router `/api/v1` dan `GET /health` sudah nyata.

## Auth Flow
- `backend/app/api/auth.py`
- Status: implemented baseline
- Works:
  - login JWT
  - login success/failure security log
  - `/auth/me`
- Notes:
  - frontend login + auth cookie flow sudah terhubung

## Worker Auth Strategy
- Status: implemented baseline
- Current approach:
  - endpoint event worker menerima `X-Worker-Key`
  - request tanpa bearer token atau worker key ditolak
- Missing:
  - jika worker dipisah proses/host penuh, perlu dipastikan pemakaian `X-Worker-Key` lewat HTTP client nyata
  - rotation/secret management policy runtime

## Sector Flow
- `backend/app/api/sectors.py`
- Status: implemented baseline
- Works:
  - list sectors by accessible mapping
  - create/update sector
  - security log for config change
- Missing:
  - deactivate/reactivate operational flow detail

## Camera Flow
- `backend/app/api/cameras.py`
- Status: implemented baseline, field validation pending
- Works:
  - list/create/get camera
  - stream endpoint reference returned as relay URL
- Works now:
  - `POST /cameras/{camera_id}/test` memakai ffmpeg RTSP/frame probe nyata
  - success menandai kamera `online`, failure menandai `offline`, membuat security log, dan mengembalikan 503
- Gap:
  - hasil uji terhadap CCTV/network production nyata belum ditutup

## Alarm Device Flow
- `backend/app/api/alarm_devices.py`
- Status: minimum working
- Works:
  - list/create alarm device
  - default topic generation dari `sector_id`
  - `POST /alarm-devices/{device_id}/test` mencoba publish command MQTT nyata
  - `POST /alarm-devices/heartbeat` update `status` dan `last_seen`
  - `POST /alarm-devices/sweep-stale` menandai device lama menjadi offline
  - log keamanan untuk `device_auth_failure` dan `heartbeat_timeout`
- Works now:
  - sweep stale juga berjalan otomatis dari worker maintenance cycle
- Gap:
  - worker health/ops production perlu memastikan automation benar-benar hidup

## Stream Flow
- `backend/app/api/streams.py`
- Status: minimum working
- Works:
  - endpoint mengembalikan MJPEG stream dari frame store in-memory
  - tetap role-aware dan tidak mengekspos RTSP mentah
- Gaps:
  - belum ada differentiation detection overlay stream
  - stream bergantung pada worker runtime mengisi frame store

## Detection Event Flow
- `backend/app/api/events.py`
- Status: partially implemented, but improved
- Works:
  - create `Detection`
  - classify APD dasar
  - create `Violation`, `Notification`, `AlarmLog` queue hanya saat `confirmed_violation = true`
  - menerima auth worker via `X-Worker-Key`
- Gaps:
  - local YOLO model-load smoke sudah berhasil, tetapi inferensi frame CCTV nyata/class threshold belum tervalidasi
  - production-like worker tidak memakai no-op fallback, tetapi worker health/reporting masih perlu production hardening
  - publish ke broker sudah dicoba dari backend, tetapi validasi lifecycle broker/device nyata masih belum ditutup end-to-end

## Violations Flow
- `backend/app/api/violations.py`
- Status: implemented baseline
- Works:
  - list/detail violation by accessible sector
  - list notifications by violation
- Missing:
  - follow-up/ack workflow update endpoint

## Analytics Flow
- `backend/app/api/analytics.py`
- Status: implemented baseline summary only
- Works:
  - aggregate langsung dari violation/alarm/notification
- Decision:
  - `analytics_daily` belum dipakai sekarang dan resmi ditunda
  - dashboard analytics memakai summary query live sampai kebutuhan agregasi harian benar-benar diperlukan

## Logs Flow
- `backend/app/api/logs.py`
- Status: implemented baseline
- Works:
  - read latest security logs
- Gaps:
  - log MQTT connect/disconnect lifecycle masih belum ada

## Settings Flow
- `backend/app/api/settings.py`
- Status: implemented baseline
- Works:
  - list and upsert runtime settings
- Gap:
  - belum jelas siapa yang consume setting runtime secara live selain config static app

## Users Flow
- `backend/app/api/users.py`
- Status: implemented baseline
- Works:
  - list user untuk admin
  - expose role, status, dan ringkasan scope sektor untuk frontend
- Gaps:
  - belum ada create/update/deactivate user workflow

## Overall Conclusion
- Backend foundation sekarang sudah usable untuk CRUD/auth/logging baseline plus worker runtime dasar, publish alarm MQTT dasar, heartbeat ingest, stale sweep manual/otomatis via worker maintenance, endpoint users, dan MJPEG relay minimum working.
- Flow inti monitoring APD masih belum selesai penuh karena inferensi YOLO pada frame CCTV nyata, worker health/ops, dan validasi perangkat nyata belum terhubung end-to-end.
