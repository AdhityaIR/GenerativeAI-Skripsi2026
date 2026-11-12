'use client';
import { useState } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import { BarChart2, Brain, Languages, TrendingUp, AlertTriangle, ClipboardCheck, Lightbulb, GitCompare } from 'lucide-react';
import { BloomChart } from '@/components/features/analysis/BloomChart';
import { DifficultyChart } from '@/components/features/analysis/DifficultyChart';
import { AnalysisDetailCard } from '@/components/features/analysis/AnalysisDetailCard';
import { SemanticAnalysisCard } from '@/components/features/analysis/SemanticAnalysisCard';
import { useAnalysis } from '@/hooks/useAnalysis';
import { useAppStore } from '@/store/useAppStore';

const tabs = [
  { id: 'bloom',          label: 'Taksonomi Bloom',       icon: BarChart2 },
  { id: 'difficulty',     label: 'Estimasi Kesulitan',     icon: TrendingUp,    hidden: true },
  { id: 'complexity',     label: 'Kompleksitas Kognitif',  icon: Brain },
  { id: 'linguistic',     label: 'Analisis Linguistik',    icon: Languages,     hidden: true },
  { id: 'ambiguity',      label: 'Deteksi Ambiguitas',     icon: AlertTriangle, hidden: true },
  { id: 'review',         label: 'Item Review',            icon: ClipboardCheck },
  { id: 'recommendation', label: 'Rekomendasi',            icon: Lightbulb },
  { id: 'semantic',       label: 'Analisis Semantik',      icon: GitCompare },
];

export function AnalysisTabs() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { materialContent } = useAppStore();
  const { stats, isAnalyzing, analysisError, runAnalysis } = useAnalysis();
  const [activeTab, setActiveTab] = useState(searchParams.get('tab') || 'bloom');

  const handleTabChange = (tabId: string) => {
    setActiveTab(tabId);
    router.push(`/analyses?tab=${tabId}`, { scroll: false });
  };

  const handleRunAnalysis = () => {
    runAnalysis(materialContent || '');
  };

  const renderTabContent = () => {
    switch (activeTab) {
      case 'bloom':
        return (
          <div>
            <h3 className="text-xl font-semibold text-dark mb-6 flex items-center gap-2">
              <BarChart2 className="w-5 h-5 text-primary" />
              Distribusi Level Kognitif Bloom (C1–C6)
            </h3>
            <div className="h-[300px] mb-8">
              <BloomChart data={stats.bloomDistribution} />
            </div>
            <AnalysisDetailCard type="bloom" stats={stats} />
          </div>
        );
      case 'difficulty':
        return (
          <div>
            <h3 className="text-xl font-semibold text-dark mb-6 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-primary" />
              Estimasi Tingkat Kesulitan
            </h3>
            <div className="h-[300px] mb-8">
              <DifficultyChart data={stats.difficultyDistribution} />
            </div>
            <AnalysisDetailCard type="difficulty" stats={stats} />
          </div>
        );
      case 'semantic':
        return <SemanticAnalysisCard stats={stats} />;
      default:
        return <AnalysisDetailCard type={activeTab} stats={stats} />;
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-card mb-8">

      {/* ── Tombol Analisis LLM ── */}
      <div className="px-5 pt-5 flex items-center justify-between gap-4">
        <p className="text-sm text-gray-500">
          {stats.apiData
            ? ' Analisis LLM selesai — menampilkan hasil lengkap dan rekomendasi.'
            : ' Klik tombol untuk menjalankan analisis LLM (Qwen)'}
        </p>
        <button
          onClick={handleRunAnalysis}
          disabled={isAnalyzing || stats.totalQuestions === 0}
          className="px-5 py-2.5 bg-primary text-white rounded-xl font-medium hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-all"
        >
          {isAnalyzing ? (
            <>
              <span className="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full" />
              Menganalisis...
            </>
          ) : (
            <>
              <Brain className="w-4 h-4" />
              {stats.apiData ? 'Analisis Ulang' : 'Analisis dengan LLM'}
            </>
          )}
        </button>
      </div>

      {/* Error */}
      {analysisError && (
        <div className="mx-5 mt-3 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600">
          ⚠ {analysisError}
        </div>
      )}

      {/* ── Tabs ── */}
      <div className="flex flex-wrap gap-2 p-5 border-b mt-4">
        {tabs.filter(tab => !tab.hidden).map((tab) => (
          <button
            key={tab.id}
            onClick={() => handleTabChange(tab.id)}
            className={`flex-1 min-w-[140px] px-4 py-3 rounded-xl font-medium transition-all flex items-center justify-center gap-2 text-sm ${
              activeTab === tab.id
                ? 'bg-primary text-white'
                : 'bg-white border-2 border-gray-light hover:border-primary hover:bg-primary/5'
            }`}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {/* ── Content ── */}
      <div className="p-8">
        {renderTabContent()}
      </div>
    </div>
  );
}