import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "APD Monitor Dashboard",
  description: "Dashboard monitoring kepatuhan APD berbasis CCTV IP Camera, YOLOv8, MQTT alarm, dan WhatsApp.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  );
}
