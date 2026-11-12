'use client';
import { HeroSection } from '@/components/features/home/HeroSection';
import { FeatureGrid } from '@/components/features/home/FeatureGrid';

export default function HomePage() {
  return (
    <div className="bg-[#0a0a0f]">
      <HeroSection />
      <FeatureGrid />
    </div>
  );
}