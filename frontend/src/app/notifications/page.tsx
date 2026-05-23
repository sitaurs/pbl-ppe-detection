import { DashboardShell } from "@/components/dashboard-shell";
import { EmptyState, Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Notification } from "@/lib/app-types";
import { reconcileNotificationAction, retryNotificationAction } from "./actions";

export default async function NotificationsPage() {
  const notifications = await apiFetchSafe<Notification[]>("/api/v1/notifications", []);
  return (
    <DashboardShell title="Notification Log" subtitle="Riwayat WhatsApp dari go-whatsapp-web-multidevice VPS, termasuk status delivery, retry, dead-letter, provider id, dan reconciliation manual.">
      <Panel title="WhatsApp Notifications">
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Violation</th><th>Recipient</th><th>Channel</th><th>Status</th><th>Attempts</th><th>Provider</th><th>Error</th><th>Actions</th></tr></thead>
            <tbody>
              {notifications.map((item) => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td>{item.violation_id}</td>
                  <td>{item.recipient_name ?? "-"}<br /><span className="muted">{item.recipient_phone ?? "-"}</span></td>
                  <td>{item.channel}</td>
                  <td><StatusPill tone={item.delivery_status === "sent" ? "safe" : item.delivery_status === "dead_letter" ? "danger" : "info"}>{item.delivery_status}</StatusPill></td>
                  <td>{item.attempt_count}<br /><span className="muted">next: {item.next_attempt_at ? new Date(item.next_attempt_at).toLocaleString("id-ID") : "-"}</span></td>
                  <td>{item.provider_message_id ?? "-"}</td>
                  <td className="muted">{item.last_error ?? "-"}</td>
                  <td>
                    <div className="form-actions">
                      <form action={retryNotificationAction}>
                        <input type="hidden" name="notification_id" value={item.id} />
                        <button className="button-secondary" type="submit" disabled={item.delivery_status === "sent"}>Retry</button>
                      </form>
                      <form action={reconcileNotificationAction}>
                        <input type="hidden" name="notification_id" value={item.id} />
                        <button className="button-secondary" type="submit">Check</button>
                      </form>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {notifications.length === 0 ? <EmptyState title="Belum ada notifikasi" description="Notification akan muncul setelah violation terkonfirmasi dan PIC sektor punya nomor WhatsApp." /> : null}
      </Panel>
    </DashboardShell>
  );
}
