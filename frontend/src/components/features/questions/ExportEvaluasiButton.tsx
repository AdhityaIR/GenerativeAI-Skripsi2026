'use client';
// frontend/src/components/features/questions/ExportEvaluasiButton.tsx
// Tombol download Excel evaluasi soal — No | Soal | Source Chunk | BLEU-4 | ROUGE-L | Relevansi
// Tambahkan komponen ini di halaman soal (questions/page.tsx)

import { useState } from 'react';
import { exportSoalEvaluasi } from '@/lib/api';
import { Question } from '@/types';
import { useAppStore } from '@/store/useAppStore';

interface Props {
  questions: Question[];
}

export function ExportEvaluasiButton({ questions }: Props) {
  const [loading, setLoading] = useState(false);
  const { selectedLevel, selectedSubject, selectedGrade } = useAppStore();

  const handleExport = async () => {
    if (!questions || questions.length === 0) return;
    setLoading(true);
    try {
      await exportSoalEvaluasi({
        questions: questions.map((q) => ({
          number: q.number,
          text: q.text,
          bloom_level: q.bloom_level,
          difficulty: q.difficulty,
          source_chunk: q.source_chunk || null,
        })),
        session_title: `${selectedSubject || 'Soal'}`,
        subject: selectedSubject,
        level: selectedLevel,
        grade: selectedGrade,
      });
    } catch (e) {
      console.error('Export gagal:', e);
      alert('Gagal export. Pastikan backend berjalan.');
    } finally {
      setLoading(false);
    }
  };

  if (!questions || questions.length === 0) return null;

  return (
    <button
      onClick={handleExport}
      disabled={loading}
      className="flex items-center gap-2 px-4 py-2 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-semibold rounded-xl transition-all shadow-md shadow-emerald-500/20"
    >
      {loading ? (
        <>
          <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          Mengekspor...
        </>
      ) : (
        <>
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
          </svg>
          Export Excel (BLEU-4 & ROUGE-L)
        </>
      )}
    </button>
  );
}