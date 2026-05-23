import { DashboardShell } from "@/components/dashboard-shell";
import { BarList, Panel, StatGrid } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { AnalyticsSummary } from "@/lib/app-types";

export default async function AnalyticsPage() {
  const summary = await apiFetchSafe<AnalyticsSummary>(
    "/api/v1/analytics/summary",
    { total_sectors: 0, total_violations: 0, total_alarm_logs: 0, violations_by_type: {}, notifications_by_status: {} },
  );
  const typeBars = Object.entries(summary.violations_by_type).map(([label, value]) => ({ label, value }));
  const notifBars = Object.entries(summary.notifications_by_status).map(([label, value]) => ({ label, value }));
  return (
    <DashboardShell title="Analitik" subtitle="Analitik kepatuhan APD untuk ranking sektor, tren, tipe pelanggaran, rasio alarm, dan keberhasilan notifikasi." actions={<button className="button-secondary">Pilih Rentang</button>}>
      <div className="grid">
        <StatGrid items={[
          { label: "Total Sector", value: String(summary.total_sectors), note: "Dari backend" },
          { label: "Total Violation", value: String(summary.total_violations), note: "Dari backend" },
          { label: "Alarm Log", value: String(summary.total_alarm_logs), note: "Published atau queued" },
          { label: "Notif Status", value: String(Object.keys(summary.notifications_by_status).length), note: "Kategori delivery" },
        ]} />
        <Panel title="Definisi Metrik Operasional">
          <p>Total violation dihitung dari tabel `violations`, alarm log dari `alarm_logs`, dan status notifikasi dari `notifications.delivery_status`. Data ini tidak memakai dummy dashboard-data.</p>
        </Panel>
        <div className="grid cols-2">
          <Panel title="Breakdown Tipe"><BarList items={typeBars.length ? typeBars : [{ label: "Belum ada", value: 0 }]} /></Panel>
          <Panel title="Breakdown Notifikasi"><BarList items={notifBars.length ? notifBars : [{ label: "Belum ada", value: 0 }]} /></Panel>
        </div>
      </div>
    </DashboardShell>
  );
}
