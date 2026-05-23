import Link from "next/link";
import type { ReactNode } from "react";
import { navigation } from "@/lib/dashboard-data";
import { logoutAction } from "@/app/login/actions";

type DashboardShellProps = {
  eyebrow?: string;
  title: string;
  subtitle: string;
  actions?: ReactNode;
  children: ReactNode;
};

export function DashboardShell({ eyebrow = "APD Monitoring", title, subtitle, actions, children }: DashboardShellProps) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link className="brand" href="/">
          <span className="brand-mark">APD</span>
          <span>
            <h1 className="brand-title">APD Monitor</h1>
            <p className="brand-subtitle">CCTV RTSP + YOLOv8 + MQTT</p>
          </span>
        </Link>
        <nav className="nav-list" aria-label="Dashboard navigation">
          {navigation.map((item) => (
            <Link key={item.href} className="nav-link" href={item.href}>
              <span>{item.label}</span>
              {item.badge ? <span className="nav-badge">{item.badge}</span> : null}
            </Link>
          ))}
        </nav>
      </aside>
      <main className="main-area">
        <header className="topbar">
          <div>
            <p className="eyebrow">{eyebrow}</p>
            <h1 className="page-title">{title}</h1>
            <p className="page-subtitle">{subtitle}</p>
          </div>
          <div className="top-actions">
            {actions}
            <form action={logoutAction}>
              <button className="button-secondary" type="submit">Logout</button>
            </form>
          </div>
        </header>
        {children}
      </main>
    </div>
  );
}
