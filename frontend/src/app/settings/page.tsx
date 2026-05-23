import { DashboardShell } from "@/components/dashboard-shell";
import { Panel } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { SystemSetting } from "@/lib/app-types";

export default async function SettingsPage() {
  const settings = await apiFetchSafe<SystemSetting[]>("/api/v1/settings", []);
  return (
    <DashboardShell title="System Settings" subtitle="Konfigurasi threshold, cooldown, model path, MQTT, dan provider WhatsApp. Secret tetap di backend/env." actions={<button className="button">Simpan</button>}>
      <Panel title="Configuration">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Key</th><th>Value</th><th>Area</th></tr></thead>
            <tbody>
              {settings.map((item) => (
                <tr key={item.key}>
                  <td><code>{item.key}</code></td>
                  <td>{item.value}</td>
                  <td>{item.key.includes("mqtt") ? "MQTT" : item.key.includes("worker") ? "Worker" : item.key.includes("detection") ? "Detection" : "System"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </DashboardShell>
  );
}
