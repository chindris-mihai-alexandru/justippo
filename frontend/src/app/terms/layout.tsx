import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Terms of Service — Justippo",
  description: "Terms and conditions for using Justippo.",
};

export default function TermsLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return children;
}
