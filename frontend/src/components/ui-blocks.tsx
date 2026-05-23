import type { ReactNode } from "react";
import type { StatusTone } from "@/lib/dashboard-data";

export function StatusPill({ children, tone = "info" }: { children: ReactNode; tone?: StatusTone }) {
  return <span className={`status-pill ${tone}`}>{children}</span>;
}

export function StatGrid({ items }: { items: { label: string; value: string; note: string }[] }) {
  return (
    <section className="grid cols-4">
      {items.map((item) => (
        <article className="stat-card" key={item.label}>
          <p className="stat-label">{item.label}</p>
          <p className="stat-value">{item.value}</p>
          <p className="stat-note">{item.note}</p>
        </article>
      ))}
    </section>
  );
}

export function Panel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="panel">
      <h2>{title}</h2>
      {children}
    </section>
  );
}

export function BarList({ items }: { items: { label: string; value: number }[] }) {
  return (
    <div className="bar-list">
      {items.map((item) => (
        <div className="bar-row" key={item.label}>
          <span>{item.label}</span>
          <span className="bar-track">
            <span className="bar-fill" style={{ width: `${item.value}%` }} />
          </span>
          <span className="muted">{item.value}%</span>
        </div>
      ))}
    </div>
  );
}


export function EmptyState({ title, description }: { title: string; description: string }) {
  return (
    <div className="empty-state">
      <strong>{title}</strong>
      <span>{description}</span>
    </div>
  );
}


export function ErrorState({ message }: { message: string }) {
  return <p className="error-text">{message}</p>;
}

export function VideoPlaceholder({ label = "Detection View" }: { label?: string }) {
  return (
    <div className="video-card" role="img" aria-label="Preview stream CCTV dengan overlay deteksi dummy">
      <div className="detection-box" />
      <div className="detection-box safe" />
      <div className="video-overlay">
        <span className="chip">{label}</span>
        <StatusPill tone="warn">1 missing helmet</StatusPill>
        <StatusPill tone="safe">1 complete APD</StatusPill>
      </div>
    </div>
  );
}
