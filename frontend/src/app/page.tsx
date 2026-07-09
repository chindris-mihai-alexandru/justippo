"use client";

import { HeroSection, FeatureSection, HowItWorksSection, TrustSection } from "@/components/landing";
import { useHealth } from "@/hooks/useHealth";
import { LANDING_SECTIONS } from "@/data/mockData";

export default function LandingPage() {
  const { status } = useHealth();

  const features = LANDING_SECTIONS.filter(
    (s): s is typeof s & { stat: string; statLabel: string; description: string } =>
      "stat" in s
  );

  return (
    <>
      <HeroSection
        headline={LANDING_SECTIONS[0].headline}
        subheadline={LANDING_SECTIONS[0].subheadline}
        status={status}
      />
      <FeatureSection features={features} />
      <HowItWorksSection />
      <TrustSection />
    </>
  );
}
