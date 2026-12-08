import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MemoraNexus Console",
  description: "MemoraNexus — Enterprise Unified Memory Engine",
  icons: {
    icon: "/memoranexus-mark.svg",
    apple: "/memoranexus-mark.svg",
  },
  manifest: "/manifest.json",
  appleWebApp: { title: "MemoraNexus" },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  // The root layout is a minimal shell. Locale-aware content,
  // providers, and <html lang> are handled in [locale]/layout.tsx.
  return children;
}
