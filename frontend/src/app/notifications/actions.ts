"use server";

import { revalidatePath } from "next/cache";
import { apiFetch } from "@/lib/server-api";
import type { Notification } from "@/lib/app-types";

function notificationId(formData: FormData): string {
  const value = formData.get("notification_id");
  if (!value) {
    throw new Error("notification_id is required");
  }
  return String(value);
}

export async function retryNotificationAction(formData: FormData) {
  await apiFetch<Notification>(`/api/v1/notifications/${notificationId(formData)}/retry`, { method: "POST" });
  revalidatePath("/notifications");
}

export async function reconcileNotificationAction(formData: FormData) {
  await apiFetch(`/api/v1/notifications/${notificationId(formData)}/reconcile`, { method: "POST" });
  revalidatePath("/notifications");
}
