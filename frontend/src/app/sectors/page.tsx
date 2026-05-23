import { DashboardShell } from "@/components/dashboard-shell";
import { Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Sector } from "@/lib/app-types";

export default async function SectorsPage() {
  const sectors = await apiFetchSafe<Sector[]>("/api/v1/sectors", []);
  return (
    <DashboardShell title="Node/Sector Management" subtitle="1 node berarti 1 monitoring sector: CCTV IP Camera, ESP32 alarm, metadata, PIC, dan status operasional." actions={<button className="button">Tambah Sektor</button>}>
      <Panel title="Daftar Sektor">
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Sector</th><th>Location</th><th>PIC</th><th>Camera</th><th>Alarm</th><th>Status</th></tr>
            </thead>
            <tbody>
              {sectors.map((sector) => (
                <tr key={sector.id}>
                  <td>{sector.name}</td>
                  <td>{sector.location}</td>
                  <td>{sector.pic_name}<br /><span className="muted">{sector.pic_phone}</span></td>
                  <td className="muted">Lihat halaman Camera</td>
                  <td className="muted">Lihat halaman Alarm</td>
                  <td><StatusPill tone="safe">{sector.status}</StatusPill></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </DashboardShell>
  );
}
