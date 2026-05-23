import { loginAction } from "./actions";

export default async function LoginPage({ searchParams }: { searchParams?: Promise<{ error?: string }> }) {
  const params = (await searchParams) ?? {};
  const hasError = params.error === "invalid";

  return (
    <main className="login-page">
      <section className="login-hero">
        <p className="eyebrow">Secure Dashboard</p>
        <h1>Monitoring APD per sektor.</h1>
        <p>
          Login memakai backend JWT di <code>/api/v1/auth/login</code>. Gunakan akun yang diprovisikan untuk environment ini.
        </p>
        <div className="top-actions" style={{ justifyContent: "flex-start" }}>
          <span className="chip">RTSP credentials backend-side</span>
          <span className="chip">PIC sector scoped</span>
        </div>
      </section>
      <section className="login-card-wrap">
        <div className="login-card">
          <h2>Masuk Dashboard</h2>
          <p className="muted">Untuk bootstrap lokal, atur kredensial lewat env backend sebelum menjalankan seed database.</p>
          {hasError ? <p className="error-text">Username atau password salah.</p> : null}
          <form action={loginAction} className="form-grid">
            <div className="field">
              <label htmlFor="username">Username</label>
              <input id="username" name="username" placeholder="admin" />
            </div>
            <div className="field">
              <label htmlFor="password">Password</label>
              <input id="password" name="password" placeholder="Masukkan password" type="password" />
            </div>
            <button className="button" type="submit">Masuk</button>
          </form>
        </div>
      </section>
    </main>
  );
}
