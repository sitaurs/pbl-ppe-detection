# Production Ops Runbook

## Scope
- Runbook ini untuk deployment production-target setelah `docker-compose.production.example.yml` disalin menjadi manifest host nyata.
- Jangan simpan secret nyata di repo. Gunakan `.env.production` lokal host atau secret manager.

## Health And Metrics
- API liveness: `GET /health` harus mengembalikan `{"status":"ok"}`.
- API readiness: `GET /health/ready` harus mengembalikan database `ok`; 503 berarti API tidak siap menerima traffic.
- Metrics internal: `GET /metrics` menghasilkan Prometheus text dengan `pbl_api_ready`, total violation, notification, dead-letter WhatsApp, dan alarm device offline.
- Worker health: file `WORKER_HEALTH_PATH` harus ada dan diperbarui tiap cycle; healthcheck compose memakai `test -s /app/worker-health.json`.
- MQTT bridge: proses `python -m app.mqtt_bridge` harus aktif untuk consume `pbl/devices/+/heartbeat` dan `pbl/sectors/+/alarm/status` ke DB/security log.

## Alert Minimum
- Alert jika `/health/ready` gagal lebih dari 2 menit.
- Alert jika worker health file tidak berubah melebihi 2 kali `WORKER_POLL_INTERVAL_SECONDS`.
- Alert jika `pbl_notifications_dead_letter_total` naik.
- Alert jika alarm device offline naik mendadak atau heartbeat tidak masuk.
- Alert jika storage snapshot/model mendekati penuh.

## Backup
- Backup PostgreSQL harian minimum dengan `pg_dump` dari container/host database.
- Script referensi: `scripts/backup-postgres.sh` dengan env `DATABASE_URL` dan opsional `BACKUP_DIR`. Jika host tidak punya `pg_dump`, set `POSTGRES_CONTAINER=<container>` agar script memakai tool dari container Postgres.
- Backup snapshot evidence sesuai retention sekolah/lab; jangan hapus snapshot yang masih terkait investigasi pelanggaran.
- Backup model file `best.pt`/archive dan `.env.production` secara terpisah di secret storage yang terenkripsi.
- Uji restore ke database staging sebelum menyebut backup valid.

## Restore
- Stop API/worker agar tidak menulis data baru.
- Restore database dari dump terakhir yang dipilih.
- Script referensi: `scripts/restore-postgres.sh <backup.dump>` dengan env `DATABASE_URL`. Jika host tidak punya `pg_restore`, set `POSTGRES_CONTAINER=<container>`.
- Restore volume snapshot/model yang sesuai waktu backup.
- Jalankan `alembic upgrade head` pada versi aplikasi target.
- Start API, cek `/health/ready`, lalu start worker dan cek worker health file.

## Rollback
- Rollback image/container ke tag sebelumnya yang sudah lulus healthcheck.
- Jangan rollback migration destruktif tanpa restore database atau prosedur downgrade yang sudah diuji.
- Jika rollback karena GOWA/MQTT/provider, matikan worker sementara bila perlu untuk mencegah retry storm.
- Catat waktu rollback, versi lama/baru, migration revision, dan dampak data.

## Staging Evidence Required
- Backend tests, frontend typecheck/build, migration, seed production-mode, Docker build, compose config, health/metrics, GOWA delivery, MQTT/ESP32, dan real CCTV flow harus punya bukti sebelum go-live.
- Local backup/restore drill terakhir berhasil ke database sementara `pbl_apd_restore_drill`; production restore/rollback drill masih wajib dilakukan sebelum go-live.
