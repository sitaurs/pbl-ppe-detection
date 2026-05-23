import { DashboardShell } from "@/components/dashboard-shell";
import { EmptyState, Panel, StatusPill } from "@/components/ui-blocks";
import { apiFetchSafe } from "@/lib/server-api";
import type { Sector, UserListItem } from "@/lib/app-types";
import { createUserAction, deactivateUserAction, updateUserAction } from "./actions";

const roles = ["admin/developer", "pic", "auditor", "superuser"];
const statuses = ["active", "inactive"];

function SectorCheckboxes({ sectors, selectedScope }: { sectors: Sector[]; selectedScope?: string }) {
  return (
    <div className="checkbox-grid">
      {sectors.map((sector) => {
        const checked = selectedScope ? selectedScope.includes(sector.name) : false;
        return (
          <label key={sector.id} className="checkbox-row">
            <input type="checkbox" name="sector_ids" value={sector.id} defaultChecked={checked} />
            <span>{sector.name}</span>
          </label>
        );
      })}
    </div>
  );
}

export default async function UsersPage() {
  const users = await apiFetchSafe<UserListItem[]>("/api/v1/users", []);
  const sectors = await apiFetchSafe<Sector[]>("/api/v1/sectors", []);
  return (
    <DashboardShell title="User & Role Management" subtitle="Kelola role superuser, admin/developer, PIC, dan auditor. PIC dibatasi oleh mapping user_sectors.">
      <Panel title="Tambah User Operasional">
        <form action={createUserAction} className="form-grid">
          <div className="grid cols-3">
            <div className="field"><label>Nama</label><input name="name" required placeholder="PIC Shift A" /></div>
            <div className="field"><label>Username</label><input name="username" required placeholder="pic-shift-a" /></div>
            <div className="field"><label>Password awal</label><input name="password" required minLength={8} type="password" /></div>
            <div className="field"><label>Role</label><select name="role" defaultValue="pic">{roles.map((role) => <option key={role}>{role}</option>)}</select></div>
            <div className="field"><label>Status</label><select name="status" defaultValue="active">{statuses.map((item) => <option key={item}>{item}</option>)}</select></div>
            <div className="field"><label>Sektor PIC</label><SectorCheckboxes sectors={sectors} /></div>
          </div>
          <div className="form-actions"><button className="button" type="submit">Buat User</button></div>
        </form>
      </Panel>

      <Panel title="Users">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Name</th><th>Username</th><th>Role</th><th>Scope</th><th>Status</th><th>Update</th><th>Deactivate</th></tr></thead>
            <tbody>
              {users.map((user) => (
                <tr key={user.username}>
                  <td>{user.name}</td>
                  <td>{user.username}</td>
                  <td><code>{user.role}</code></td>
                  <td>{user.sector_scope}</td>
                  <td><StatusPill tone={user.status === "active" ? "safe" : "info"}>{user.status}</StatusPill></td>
                  <td>
                    <form action={updateUserAction} className="inline-form">
                      <input type="hidden" name="user_id" value={user.id} />
                      <input name="name" defaultValue={user.name} aria-label={`Nama ${user.username}`} />
                      <input name="password" type="password" minLength={8} placeholder="Password baru opsional" aria-label={`Password ${user.username}`} />
                      <select name="role" defaultValue={user.role} aria-label={`Role ${user.username}`}>{roles.map((role) => <option key={role}>{role}</option>)}</select>
                      <select name="status" defaultValue={user.status} aria-label={`Status ${user.username}`}>{statuses.map((item) => <option key={item}>{item}</option>)}</select>
                      <SectorCheckboxes sectors={sectors} selectedScope={user.sector_scope} />
                      <button className="button-secondary" type="submit">Update</button>
                    </form>
                  </td>
                  <td>
                    <form action={deactivateUserAction}>
                      <input type="hidden" name="user_id" value={user.id} />
                      <button className="button-secondary" type="submit" disabled={user.status !== "active"}>Deactivate</button>
                    </form>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {users.length === 0 ? <EmptyState title="Belum ada user" description="Login admin diperlukan untuk mengambil daftar user dari backend." /> : null}
      </Panel>
    </DashboardShell>
  );
}
