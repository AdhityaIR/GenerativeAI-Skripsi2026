import { useState } from 'react';
import { useAppStore } from '@/store/useAppStore';
import { generateQuestions } from '@/lib/api';

export function useQuestions() {
  const [error, setError] = useState<string | null>(null);
  const { setLoading, setGeneratedQuestions } = useAppStore();

  const generate = async (settings: {
    materialContent: string;
    subjectCode: string;
    level: string;
    grade: string;
    count: number;
    bloomLevel: string;
  }) => {
    try {
      setLoading(true);
      setError(null);

      const response = await generateQuestions(settings);

      if (response.success && response.questions) {
        setGeneratedQuestions(response.questions);
        return true;
      } else {
        setError(response.message || 'Gagal generate soal');
        return false;
      }
    } catch (err) {
      setError('Terjadi kesalahan saat generate soal');
      return false;
    } finally {
      setLoading(false);
    }
  };

  const updateQuestion = (id: string, newText: string) => {
    const { generatedQuestions, setGeneratedQuestions } = useAppStore.getState();
    const updated = generatedQuestions.map((q) =>
      q.id === id ? { ...q, text: newText, lastEdited: new Date().toISOString() } : q
    );
    setGeneratedQuestions(updated);
  };

  const deleteQuestion = (id: string) => {
    const { generatedQuestions, setGeneratedQuestions } = useAppStore.getState();
    const updated = generatedQuestions.filter((q) => q.id !== id);
    setGeneratedQuestions(updated);
  };

  return {
    generate,
    updateQuestion,
    deleteQuestion,
    error,
    clearError: () => setError(null),
  };
}