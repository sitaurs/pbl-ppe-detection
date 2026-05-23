"use server";

import { revalidatePath } from "next/cache";

import { apiFetch } from "@/lib/server-api";

function formString(formData: FormData, key: string): string {
  return String(formData.get(key) ?? "").trim();
}

function sectorIdsFromForm(formData: FormData): number[] {
  return formData
    .getAll("sector_ids")
    .map((value) => Number(value))
    .filter((value) => Number.isInteger(value) && value > 0);
}

export async function createUserAction(formData: FormData) {
  await apiFetch("/api/v1/users", {
    method: "POST",
    body: {
      name: formString(formData, "name"),
      username: formString(formData, "username"),
      password: String(formData.get("password") ?? ""),
      role: formString(formData, "role"),
      status: formString(formData, "status") || "active",
      sector_ids: sectorIdsFromForm(formData),
    },
  });
  revalidatePath("/users");
}

export async function updateUserAction(formData: FormData) {
  const userId = formString(formData, "user_id");
  const password = String(formData.get("password") ?? "");
  const payload: Record<string, unknown> = {
    name: formString(formData, "name"),
    role: formString(formData, "role"),
    status: formString(formData, "status"),
    sector_ids: sectorIdsFromForm(formData),
  };
  if (password) {
    payload.password = password;
  }
  await apiFetch(`/api/v1/users/${userId}`, { method: "PATCH", body: payload });
  revalidatePath("/users");
}

export async function deactivateUserAction(formData: FormData) {
  const userId = formString(formData, "user_id");
  await apiFetch(`/api/v1/users/${userId}/deactivate`, { method: "POST" });
  revalidatePath("/users");
}
