// frontend/src/hooks/useAnalysis.ts
import { useState, useMemo } from 'react';
import { useAppStore } from '@/store/useAppStore';
import { BloomLevel } from '@/types';
import { analyzeQuestions } from '@/lib/api';

export function useAnalysis() {
  const { generatedQuestions } = useAppStore();
  const [apiData, setApiData] = useState<any>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisError, setAnalysisError] = useState<string | null>(null);

  // ── Stats dari frontend (lokal, cepat) ──────────────────────────────────
  const stats = useMemo(() => {
    if (generatedQuestions.length === 0) {
      return {
        avgBloom: 'C3' as BloomLevel,
        avgDifficulty: 'Sedang' as const,
        qualityScore: 0,
        totalQuestions: 0,
        bloomDistribution: { C1: 0, C2: 0, C3: 0, C4: 0, C5: 0, C6: 0 },
        difficultyDistribution: { Rendah: 0, Sedang: 0, Tinggi: 0 },
        complexityDistribution: { Sederhana: 0, Menengah: 0, Kompleks: 0 },
        linguisticStats: { avgWordCount: 0, minWordCount: 0, maxWordCount: 0 },
        hotsCount: 0,
        lotsCount: 0,
        hotsPercentage: 0,
        lotsPercentage: 0,
        recommendations: [] as string[],
      };
    }

    const bloomDistribution = generatedQuestions.reduce((acc, q) => {
      const bl = (q.bloom_level || (q as any).bloomLevel || 'C3').toUpperCase() as BloomLevel;
      acc[bl] = (acc[bl] || 0) + 1;
      return acc;
    }, { C1: 0, C2: 0, C3: 0, C4: 0, C5: 0, C6: 0 } as Record<BloomLevel, number>);

    const bloomValues: Record<string, number> = { C1: 1, C2: 2, C3: 3, C4: 4, C5: 5, C6: 6 };
    const avgBloomValue = generatedQuestions.reduce((sum, q) => {
      const bl = (q.bloom_level || (q as any).bloomLevel || 'C3').toUpperCase();
      return sum + (bloomValues[bl] || 3);
    }, 0) / generatedQuestions.length;

    const avgBloom = (
      avgBloomValue >= 5.5 ? 'C6' :
      avgBloomValue >= 4.5 ? 'C5' :
      avgBloomValue >= 3.5 ? 'C4' :
      avgBloomValue >= 2.5 ? 'C3' :
      avgBloomValue >= 1.5 ? 'C2' : 'C1'
    ) as BloomLevel;

    const difficultyDistribution = generatedQuestions.reduce((acc, q) => {
      const diff = q.difficulty || 'Sedang';
      acc[diff] = (acc[diff] || 0) + 1;
      return acc;
    }, { Rendah: 0, Sedang: 0, Tinggi: 0 } as Record<string, number>);

    const difficultyValues: Record<string, number> = { Rendah: 1, Sedang: 2, Tinggi: 3 };
    const avgDifficultyValue = generatedQuestions.reduce((sum, q) => {
      return sum + (difficultyValues[q.difficulty] || 2);
    }, 0) / generatedQuestions.length;

    const avgDifficulty = (
      avgDifficultyValue >= 2.5 ? 'Tinggi' :
      avgDifficultyValue >= 1.5 ? 'Sedang' : 'Rendah'
    ) as 'Rendah' | 'Sedang' | 'Tinggi';

    const qualityScore = Math.round(
      generatedQuestions.reduce((sum, q) => sum + (q.quality_score || (q as any).qualityScore || 80), 0)
      / generatedQuestions.length
    );

    const complexityDistribution = generatedQuestions.reduce((acc, q) => {
      const comp = q.complexity || 'Menengah';
      acc[comp] = (acc[comp] || 0) + 1;
      return acc;
    }, { Sederhana: 0, Menengah: 0, Kompleks: 0 } as Record<string, number>);

    const wordCounts = generatedQuestions.map(q => q.word_count || (q as any).wordCount || 0);
    const linguisticStats = {
      avgWordCount: Math.round(wordCounts.reduce((a, b) => a + b, 0) / wordCounts.length),
      minWordCount: Math.min(...wordCounts),
      maxWordCount: Math.max(...wordCounts),
    };

    const hotsCount = generatedQuestions.filter(q =>
      ['C4', 'C5', 'C6'].includes((q.bloom_level || (q as any).bloomLevel || '').toUpperCase())
    ).length;
    const lotsCount = generatedQuestions.length - hotsCount;
    const hotsPercentage = Math.round((hotsCount / generatedQuestions.length) * 100);
    const lotsPercentage = 100 - hotsPercentage;

    const recommendations: string[] = [];
    if (hotsPercentage < 40) recommendations.push('Tingkatkan proporsi soal HOTS (C4-C6) minimal 40%');
    if (bloomDistribution.C1 > generatedQuestions.length * 0.3) recommendations.push('Kurangi soal level C1 yang terlalu banyak');
    if (difficultyDistribution.Tinggi > generatedQuestions.length * 0.5) recommendations.push('Seimbangkan tingkat kesulitan soal');
    if (qualityScore < 80) recommendations.push('Perbaiki kualitas soal dengan memperhatikan kejelasan dan konteks');
    if (recommendations.length === 0) recommendations.push(' Kualitas soal sudah baik!');

    return {
      avgBloom, avgDifficulty, qualityScore,
      totalQuestions: generatedQuestions.length,
      bloomDistribution, difficultyDistribution, complexityDistribution,
      linguisticStats, hotsCount, lotsCount, hotsPercentage, lotsPercentage,
      recommendations,
    };
  }, [generatedQuestions]);

  // ── Fungsi panggil API backend (LLM analysis) ────────────────────────────
  const runAnalysis = async (materialContent?: string) => {
    if (generatedQuestions.length === 0) return;
    setIsAnalyzing(true);
    setAnalysisError(null);
    try {
      const response = await analyzeQuestions(generatedQuestions, materialContent || '');
      if (response.success) {
        setApiData(response);
      } else {
        setAnalysisError(response.message || 'Analisis gagal');
      }
    } catch (err: any) {
      setAnalysisError(err.message || 'Terjadi kesalahan saat analisis');
    } finally {
      setIsAnalyzing(false);
    }
  };

  // ── Data gabungan: lokal + API ───────────────────────────────────────────
  const fullStats = useMemo(() => {
    if (!apiData) return { ...stats, apiData: null };
    const d = apiData.dimensions || {};
    return {
      ...stats,
      // Override dengan data API yang lebih akurat
      ...(apiData.stats || {}),
      apiData,
      // Per dimensi
      bloomData: d.bloom || null,
      difficultyData: d.difficulty || null,
      complexityData: d.complexity || null,
      linguisticData: d.linguistic || null,
      ambiguityData: d.ambiguity || null,
      itemReviewData: d.item_review || null,
      recommendationData: d.recommendation || null,
      semanticData: d.semantic || null,
    };
  }, [stats, apiData]);

  return { stats: fullStats, isAnalyzing, analysisError, runAnalysis };
}