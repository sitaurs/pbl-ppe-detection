import { NextRequest } from "next/server";

import { API_BASE_URL } from "@/lib/server-api";

export async function GET(_request: NextRequest, { params }: { params: Promise<{ id: string }> }) {
  const token = _request.cookies.get("auth_token")?.value;
  if (!token) {
    return new Response("Unauthorized", { status: 401 });
  }

  const { id } = await params;
  const response = await fetch(`${API_BASE_URL}/api/v1/streams/cameras/${id}/mjpeg`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });

  return new Response(response.body, {
    status: response.status,
    headers: {
      "Content-Type": response.headers.get("Content-Type") ?? "multipart/x-mixed-replace; boundary=frame",
      "Cache-Control": "no-store",
    },
  });
}
