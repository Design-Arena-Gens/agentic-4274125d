import "./globals.css";
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { I18nProvider } from "../components/i18n-provider";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Telegram Relay Hub",
  description: "Automated Telegram DM filtering and forwarding",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <I18nProvider>{children}</I18nProvider>
      </body>
    </html>
  );
}
