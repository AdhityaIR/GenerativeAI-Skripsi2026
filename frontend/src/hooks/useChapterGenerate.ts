// frontend/src/hooks/useChapterGenerate.ts
'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAppStore } from '@/store/useAppStore';

// API_BASE sudah include /api/v1 dari .env.local
const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export interface Chapter {
  number: number;
  title: string;
  word_count: number;
  page_hint: string | null;
  preview: string;
}

export function useChapterGenerate() {
  const router = useRouter();
  const { materialContent, selectedLevel, selectedSubject, selectedGrade, questionCount, bloomLevel } = useAppStore();

  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [selectedChapters, setSelectedChapters] = useState<number[]>([]);
  const [isDetecting, setIsDetecting] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [detected, setDetected] = useState(false);

  const detectChapters = async () => {
    if (!materialContent.trim()) {
      setError('Upload atau isi materi terlebih dahulu');
      return;
    }
    setIsDetecting(true);
    setError(null);
    try {
      // Pakai API_BASE langsung — sudah include /api/v1
      const res = await fetch(`${API_BASE}/chapters/detect`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ material_content: materialContent }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Gagal mendeteksi bab');
      }
      const data = await res.json();
      setChapters(data.chapters);
      setSelectedChapters(data.chapters.map((c: Chapter) => c.number));
      setDetected(true);
    } catch (e: any) {
      setError(e.message || 'Terjadi kesalahan');
    } finally {
      setIsDetecting(false);
    }
  };

  const toggleChapter = (num: number) => {
    setSelectedChapters(prev =>
      prev.includes(num) ? prev.filter(n => n !== num) : [...prev, num]
    );
  };

  const selectAll = () => setSelectedChapters(chapters.map(c => c.number));
  const clearAll = () => setSelectedChapters([]);

  const generateByChapters = async () => {
    if (selectedChapters.length === 0) {
      setError('Pilih minimal 1 bab');
      return;
    }
    if (!selectedSubject) {
      setError('Pilih mata pelajaran terlebih dahulu');
      return;
    }
    setIsGenerating(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/chapters/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          material_content: materialContent,
          selected_chapters: selectedChapters.sort((a, b) => a - b),
          subject_code: selectedSubject,
          level: selectedLevel,
          grade: selectedGrade,
          count: questionCount,
          bloom_level: bloomLevel,
        }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Gagal generate soal');
      }
      const data = await res.json();
      const store = useAppStore.getState();
      store.setGeneratedQuestions(data.questions);
      router.push('/questions');
    } catch (e: any) {
      setError(e.message || 'Terjadi kesalahan saat generate');
    } finally {
      setIsGenerating(false);
    }
  };

  return {
    chapters,
    selectedChapters,
    isDetecting,
    isGenerating,
    error,
    detected,
    detectChapters,
    toggleChapter,
    selectAll,
    clearAll,
    generateByChapters,
  };
}