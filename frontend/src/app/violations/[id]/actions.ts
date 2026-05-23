"use server";

import { revalidatePath } from "next/cache";

import { apiFetch } from "@/lib/server-api";

export async function updateViolationFollowupAction(formData: FormData) {
  const violationId = String(formData.get("violation_id") ?? "").trim();
  const statusFollowup = String(formData.get("status_followup") ?? "").trim();
  await apiFetch(`/api/v1/violations/${violationId}/followup`, {
    method: "PATCH",
    body: { status_followup: statusFollowup },
  });
  revalidatePath("/violations");
  revalidatePath(`/violations/${violationId}`);
}
