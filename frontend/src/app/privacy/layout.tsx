import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Privacy Policy — Justippo",
  description: "Privacy and data protection policy for Justippo.",
};

export default function PrivacyLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return children;
}
