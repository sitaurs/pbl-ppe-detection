import { DashboardShell } from "@/components/dashboard-shell";
import { Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { AlarmDevice } from "@/lib/app-types";

export default async function AlarmsPage() {
  const alarmDevices = await apiFetchSafe<AlarmDevice[]>("/api/v1/alarm-devices", []);
  return (
    <DashboardShell title="Alarm Device Management" subtitle="Kelola ESP32 Dev sebagai alarm controller PAM 5V speaker via MQTT per sektor." actions={<button className="button">Pair ESP32</button>}>
      <Panel title="ESP32 Alarm Devices">
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Device</th><th>Sector</th><th>Command Topic</th><th>Status Topic</th><th>Status</th><th>Last Seen</th></tr>
            </thead>
            <tbody>
              {alarmDevices.map((device) => (
                <tr key={device.id}>
                  <td>{device.name}<br /><span className="muted">{device.device_uid}</span></td>
                  <td>{device.sector_id}</td>
                  <td><code>{device.mqtt_topic_cmd}</code></td>
                  <td><code>{device.mqtt_topic_status}</code></td>
                  <td><StatusPill tone={device.status === "online" ? "safe" : "warn"}>{device.status}</StatusPill></td>
                  <td>{device.last_seen ? new Date(device.last_seen).toLocaleString("id-ID") : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </DashboardShell>
  );
}
