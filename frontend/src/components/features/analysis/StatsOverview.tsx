'use client';

import { useAnalysis } from '@/hooks/useAnalysis';

export function StatsOverview() {
  const { stats } = useAnalysis();
  
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-10">
      <div className="bg-white rounded-2xl p-6 shadow-card text-center">
        <div className="text-4xl font-bold text-primary mb-2">{stats.avgBloom}</div>
        <div className="text-gray-600 text-sm">Rata-rata Bloom Level</div>
      </div>
      
      <div className="bg-white rounded-2xl p-6 shadow-card text-center">
        <div className="text-4xl font-bold text-warning mb-2">{stats.avgDifficulty}</div>
        <div className="text-gray-600 text-sm">Kesulitan Rata-rata</div>
      </div>
      
      <div className="bg-white rounded-2xl p-6 shadow-card text-center">
        <div className="text-4xl font-bold text-success mb-2">{stats.qualityScore}%</div>
        <div className="text-gray-600 text-sm">Skor Kualitas</div>
      </div>
    </div>
  );
}