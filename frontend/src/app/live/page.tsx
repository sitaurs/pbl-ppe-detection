import { DashboardShell } from "@/components/dashboard-shell";
import { Panel, StatusPill, VideoPlaceholder } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Camera, Sector } from "@/lib/app-types";

export default async function LiveMonitoringPage() {
  const [sectors, cameras] = await Promise.all([
    apiFetchSafe<Sector[]>("/api/v1/sectors", []),
    apiFetchSafe<Camera[]>("/api/v1/cameras", []),
  ]);
  const sector = sectors[0];
  const camera = cameras[0];

  return (
    <DashboardShell
      title="Live Monitoring"
      subtitle="Halaman live view untuk raw relay dan detection view. Browser hanya menerima endpoint relay, bukan RTSP URL."
      actions={
        <>
          <button className="button-secondary">Raw Stream</button>
          <button className="button">Detection View</button>
        </>
      }
      >
        <div className="grid cols-2">
        <Panel title={camera?.name ?? "CCTV Prototype"}>
          {camera ? <img alt={`Live ${camera.name}`} className="stream-image" src={`/api/streams/cameras/${camera.id}`} /> : <VideoPlaceholder label="MJPEG relay belum tersedia" />}
        </Panel>
        <div className="grid">
          <Panel title="Metadata Sektor">
            <p><strong>{sector?.name ?? "Belum ada sektor"}</strong></p>
            <p>Lokasi: {sector?.location ?? "-"}</p>
            <p>PIC: {sector?.pic_name ?? "-"} / {sector?.pic_phone ?? "-"}</p>
            <StatusPill tone="info">{sector?.status ?? "unknown"}</StatusPill>
          </Panel>
          <Panel title="Status Kepatuhan">
            <div className="grid cols-2">
              <StatusPill tone="info">Worker runtime active</StatusPill>
              <StatusPill tone="safe">Relay authorized</StatusPill>
              <StatusPill tone="info">Cooldown backend</StatusPill>
              <StatusPill tone={camera?.status === "online" ? "safe" : "warn"}>{camera?.status ?? "offline"}</StatusPill>
            </div>
            <p>Worker final harus memproses frame berturut-turut sebelum event dikirim ke backend.</p>
          </Panel>
        </div>
      </div>
    </DashboardShell>
  );
}
