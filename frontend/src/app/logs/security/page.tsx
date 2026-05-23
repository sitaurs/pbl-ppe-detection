import { DashboardShell } from "@/components/dashboard-shell";
import { Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { SecurityLog } from "@/lib/app-types";

export default async function SecurityLogsPage() {
  const securityLogs = await apiFetchSafe<SecurityLog[]>("/api/v1/security-logs", []);
  return (
    <DashboardShell title="Log Keamanan" subtitle="Audit login, unknown device, stream test, dan perubahan konfigurasi kamera/alarm." actions={<button className="button-secondary">Refresh</button>}>
      <Panel title="Security Events">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Time</th><th>Actor</th><th>Event</th><th>Status</th><th>Description</th></tr></thead>
            <tbody>
              {securityLogs.map((log) => (
                <tr key={log.id}>
                  <td>{log.created_at}</td>
                  <td>{log.actor_id ?? `${log.actor_type}:system`}</td>
                  <td><code>{log.event_type}</code></td>
                  <td><StatusPill tone={log.status === "failed" ? "danger" : log.status === "success" ? "safe" : "info"}>{log.status}</StatusPill></td>
                  <td>{log.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </DashboardShell>
  );
}
