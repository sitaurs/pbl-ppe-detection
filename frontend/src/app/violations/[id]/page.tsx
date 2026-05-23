import Link from "next/link";
import { DashboardShell } from "@/components/dashboard-shell";
import { Panel, StatusPill, VideoPlaceholder } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Notification, Violation } from "@/lib/app-types";
import { updateViolationFollowupAction } from "./actions";

const followupStatuses = ["pending", "acknowledged", "resolved", "dismissed"];

export default async function ViolationDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const violation = await apiFetchSafe<Violation | null>(`/api/v1/violations/${id}`, null);
  const notifications = violation
    ? await apiFetchSafe<Notification[]>(`/api/v1/violations/${id}/notifications`, [])
    : [];

  return (
    <DashboardShell title={`Violation #${id}`} subtitle="Detail snapshot, caption WhatsApp, alarm log, dan follow-up untuk PIC." actions={<Link className="button-secondary" href="/violations">Kembali</Link>}>
      <div className="grid cols-2">
        <Panel title="Snapshot Evidence">
          <VideoPlaceholder label="Snapshot placeholder" />
        </Panel>
        <div className="grid">
          <Panel title="Detail Event">
            {violation ? (
              <>
                <p><strong>{violation.violation_type}</strong> di sector #{violation.sector_id}</p>
                <p>Detection: #{violation.detection_id}</p>
                <p>Waktu: {new Date(violation.created_at).toLocaleString("id-ID")}</p>
                <StatusPill tone={violation.severity === "high" ? "danger" : "warn"}>{violation.severity}</StatusPill>
              </>
            ) : <p>Violation tidak ditemukan.</p>}
          </Panel>
          <Panel title="WhatsApp Caption">
            {notifications.length ? (
              notifications.map((item) => (
                <div key={item.id} className="stack-block">
                  <p>{item.message_caption ?? "-"}</p>
                  <p className="muted">Status: {item.delivery_status} / Penerima: {item.recipient_phone ?? "-"}</p>
                </div>
              ))
            ) : <p className="muted">Belum ada notification record.</p>}
          </Panel>
          <Panel title="Follow-up">
            {violation ? (
              <form action={updateViolationFollowupAction} className="form-grid">
                <input type="hidden" name="violation_id" value={violation.id} />
                <div className="field">
                  <label>Status Follow-up</label>
                  <select name="status_followup" defaultValue={violation.status_followup}>
                    {followupStatuses.map((status) => <option key={status}>{status}</option>)}
                  </select>
                </div>
                <p className="muted">Auditor tetap read-only. PIC hanya bisa update pelanggaran pada sektor yang ditugaskan.</p>
                <div className="form-actions"><button className="button" type="submit">Simpan Follow-up</button></div>
              </form>
            ) : <p className="muted">Tidak ada data follow-up.</p>}
          </Panel>
        </div>
      </div>
    </DashboardShell>
  );
}
