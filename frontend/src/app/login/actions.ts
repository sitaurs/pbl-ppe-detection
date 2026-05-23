"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { API_BASE_URL } from "@/lib/server-api";

export async function loginAction(formData: FormData) {
  const username = String(formData.get("username") ?? "").trim();
  const password = String(formData.get("password") ?? "");

  const response = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
    cache: "no-store",
  });

  if (!response.ok) {
    redirect("/login?error=invalid");
  }

  const body = (await response.json()) as { access_token: string };
  const secureCookie = process.env.NODE_ENV === "production";
  (await cookies()).set("auth_token", body.access_token, {
    httpOnly: true,
    sameSite: "lax",
    secure: secureCookie,
    path: "/",
  });
  redirect("/");
}

export async function logoutAction() {
  (await cookies()).delete("auth_token");
  redirect("/login");
}
