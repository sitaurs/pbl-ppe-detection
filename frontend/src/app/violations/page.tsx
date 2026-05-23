import Link from "next/link";
import { DashboardShell } from "@/components/dashboard-shell";
import { EmptyState, Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Violation } from "@/lib/app-types";

export default async function ViolationsPage() {
  const violations = await apiFetchSafe<Violation[]>("/api/v1/violations", []);
  return (
    <DashboardShell title="Daftar Pelanggaran" subtitle="Riwayat event APD yang sudah melewati konfirmasi frame, termasuk status alarm dan WhatsApp." actions={<button className="button-secondary">Export CSV</button>}>
      <Panel title="Filter & History">
        <div className="form-grid" style={{ marginBottom: 16 }}>
          <div className="grid cols-3">
            <div className="field"><label>Sektor</label><select><option>Sektor Prototype</option></select></div>
            <div className="field"><label>Status Follow-up</label><select><option>Semua</option></select></div>
            <div className="field"><label>Tipe</label><select><option>Semua pelanggaran</option></select></div>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Time</th><th>Sector & Camera</th><th>Type</th><th>Confidence</th><th>Alarm</th><th>WA</th><th>Follow-up</th><th>Action</th></tr>
            </thead>
            <tbody>
              {violations.map((item) => (
                <tr key={item.id}>
                  <td>{new Date(item.created_at).toLocaleString("id-ID")}</td>
                  <td>Sector #{item.sector_id}<br /><span className="muted">Detection #{item.detection_id}</span></td>
                  <td><StatusPill tone={item.severity === "high" ? "danger" : "warn"}>{item.violation_type}</StatusPill></td>
                  <td className="muted">Lihat detail</td>
                  <td className="muted">Cek log alarm</td>
                  <td className="muted">Cek notifications</td>
                  <td><StatusPill tone={item.status_followup === "resolved" ? "safe" : item.status_followup === "pending" ? "warn" : "info"}>{item.status_followup}</StatusPill></td>
                  <td><Link className="button-secondary" href={`/violations/${item.id}`}>Detail</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {violations.length === 0 ? <EmptyState title="Belum ada pelanggaran" description="Violation hanya dibuat setelah worker menerima confirmed violation dari stabilizer." /> : null}
      </Panel>
    </DashboardShell>
  );
}
