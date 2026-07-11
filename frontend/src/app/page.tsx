"use client";

import { HeroSection, FeatureSection, HowItWorksSection, TrustSection } from "@/components/landing";
import { LANDING_SECTIONS } from "@/data/mockData";

export default function LandingPage() {
  const features = LANDING_SECTIONS.filter(
    (s): s is typeof s & { stat: string; statLabel: string; description: string } => "stat" in s
  );

  return (
    <>
      <HeroSection
        headline={LANDING_SECTIONS[0].headline}
        subheadline={LANDING_SECTIONS[0].subheadline}
      />
      <FeatureSection features={features} />
      <HowItWorksSection />
      <TrustSection />
    </>
  );
}
