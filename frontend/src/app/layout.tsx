import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Partner Management System",
  description: "Manage partners and entities",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
