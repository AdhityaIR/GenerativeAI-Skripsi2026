'use client';

import { useAuthGuard } from '@/hooks/useAuthGuard';
import { StatsOverview } from '@/components/features/analysis/StatsOverview';
import { AnalysisTabs } from '@/components/features/analysis/AnalysisTabs';
import { ExportOptions } from '@/components/features/analysis/ExportOptions';

export default function AnalysesPage() {
  const { isAuthenticated } = useAuthGuard();
  if (!isAuthenticated) return null;
  return (
    <section className="pt-32 pb-20">
      <div className="container mx-auto px-5">
        {/* Section Title */}
        <div className="text-center mb-15">
          <h2 className="text-4xl font-bold text-dark mb-4">Analisis Dimensi Soal</h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Analisis komprehensif untuk meningkatkan kualitas soal dan pembelajaran. Temukan wawasan mendalam tentang performa soal, tingkat kesulitan, dan distribusi jawaban untuk membantu Anda membuat keputusan yang lebih baik dalam pengembangan kurikulum dan strategi pembelajaran.
          </p>
        </div>
        
        {/* Analysis Components */}
        <div className="max-w-6xl mx-auto">
          <StatsOverview />
          <AnalysisTabs />
          <ExportOptions />
        </div>
      </div>
    </section>
  );
}