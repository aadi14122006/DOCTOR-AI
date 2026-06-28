import type { Metadata } from "next";
import { Outfit } from "next/font/google";
import "./globals.css";

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-outfit",
  weight: ["300", "400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "DoctorAI - Rural Health Multi-Agent Assistant",
  description:
    "A production-grade, secure, multi-agent healthcare coordinator assisting rural and underserved communities with symptom triage, medication schedules, appointment logging, and health education.",
  keywords: [
    "DoctorAI",
    "Rural Health",
    "Multi-Agent",
    "Kaggle",
    "Symptom Checker",
    "ASHA Support",
    "Medication Adherence",
  ],
  authors: [{ name: "Antigravity Dev Team" }],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${outfit.variable}`}>
      <head>
        <link rel="icon" href="/favicon.ico" sizes="any" />
      </head>
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
