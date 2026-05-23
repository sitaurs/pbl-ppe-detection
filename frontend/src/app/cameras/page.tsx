import { DashboardShell } from "@/components/dashboard-shell";
import { Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Camera } from "@/lib/app-types";

export default async function CamerasPage() {
  const cameras = await apiFetchSafe<Camera[]>("/api/v1/cameras", []);
  return (
    <DashboardShell title="Camera Management" subtitle="Kelola CCTV IP Camera dan test stream. UI tidak pernah menampilkan RTSP URL atau password." actions={<button className="button">Tambah CCTV</button>}>
      <Panel title="CCTV IP Camera">
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Name</th><th>Sector</th><th>IP</th><th>Relay Endpoint</th><th>Status</th><th>Last Seen</th></tr>
            </thead>
            <tbody>
              {cameras.map((camera) => (
                <tr key={camera.id}>
                  <td>{camera.name}</td>
                  <td>{camera.sector_id}</td>
                  <td>{camera.ip_address}</td>
                  <td><code>{camera.stream_endpoint}</code></td>
                  <td><StatusPill tone={camera.status === "online" ? "safe" : "warn"}>{camera.status}</StatusPill></td>
                  <td>{camera.last_seen ? new Date(camera.last_seen).toLocaleString("id-ID") : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </DashboardShell>
  );
}
