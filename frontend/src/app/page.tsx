import Link from "next/link";
import { redirect } from "next/navigation";
import { DashboardShell } from "@/components/dashboard-shell";
import { BarList, Panel, StatGrid, StatusPill, VideoPlaceholder } from "@/components/ui-blocks";
import { apiFetch, apiFetchSafe, getAuthToken } from "@/lib/server-api";
import type { AnalyticsSummary, Camera, Sector, UserMe, Violation } from "@/lib/app-types";

export default async function DashboardPage() {
  if (!(await getAuthToken())) {
    redirect("/login");
  }

  const [me, sectors, cameras, violations, analytics] = await Promise.all([
    apiFetch<UserMe>("/api/v1/auth/me"),
    apiFetchSafe<Sector[]>("/api/v1/sectors", []),
    apiFetchSafe<Camera[]>("/api/v1/cameras", []),
    apiFetchSafe<Violation[]>("/api/v1/violations", []),
    apiFetchSafe<AnalyticsSummary>(
      "/api/v1/analytics/summary",
      { total_sectors: 0, total_violations: 0, total_alarm_logs: 0, violations_by_type: {}, notifications_by_status: {} },
    ),
  ]);

  const latestCamera = cameras[0];
  const stats = [
    { label: "User Aktif", value: me.role, note: me.username },
    { label: "Sektor Aktif", value: String(sectors.length), note: "Terbaca dari backend" },
    { label: "CCTV Tersedia", value: String(cameras.length), note: latestCamera ? latestCamera.status : "Belum ada kamera" },
    { label: "Pelanggaran", value: String(analytics.total_violations), note: "Aggregasi backend" },
  ];
  const trendBars = Object.entries(analytics.violations_by_type).map(([label, value]) => ({ label, value }));

  return (
    <DashboardShell
      title="Dashboard Summary"
      subtitle="Ringkasan operasional dari backend API aktif. Stream tetap melalui relay terotorisasi, bukan RTSP mentah."
      actions={
        <>
          <Link className="button-secondary" href="/live">Buka Live View</Link>
          <Link className="button" href="/violations">Lihat Pelanggaran</Link>
        </>
      }
    >
      <div className="grid">
        <StatGrid items={stats} />
        <div className="grid cols-2">
          <Panel title="Live Camera Preview">
            {latestCamera ? <img alt={`Preview ${latestCamera.name}`} className="stream-image" src={`/api/streams/cameras/${latestCamera.id}`} /> : <VideoPlaceholder />}
          </Panel>
          <Panel title="Event Feed Terbaru">
            <div className="timeline">
              {violations.slice(0, 5).map((item) => (
                <Link className="timeline-item" href={`/violations/${item.id}`} key={item.id}>
                  <strong>{new Date(item.created_at).toLocaleString("id-ID")} - {item.violation_type}</strong>
                  <span className="muted">Sector #{item.sector_id}</span>
                  <StatusPill tone={item.severity === "high" ? "danger" : "warn"}>{item.status_followup}</StatusPill>
                </Link>
              ))}
            </div>
          </Panel>
        </div>
        <Panel title="Trend Pelanggaran Mingguan">
          <BarList items={trendBars.length ? trendBars : [{ label: "Belum ada data", value: 0 }]} />
        </Panel>
      </div>
    </DashboardShell>
  );
}
