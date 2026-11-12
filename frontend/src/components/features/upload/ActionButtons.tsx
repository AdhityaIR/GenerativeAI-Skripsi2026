'use client';
import { useRouter } from 'next/navigation';
import { useAppStore } from '@/store/useAppStore';
import { useQuestions } from '@/hooks/useQuestions';
import { Zap, RotateCcw } from 'lucide-react';

export function ActionButtons() {
  const router = useRouter();
  const {
    materialContent, selectedLevel, selectedSubject,
    selectedGrade, questionCount, bloomLevel,
    isLoading, resetUpload, resetQuestions,
  } = useAppStore();
  const { generate, error } = useQuestions();

  const handleGenerate = async () => {
    if (!materialContent.trim()) {
      alert('Harap upload materi atau isi konten materi terlebih dahulu.');
      return;
    }
    if (!selectedSubject) {
      alert('Harap pilih mata pelajaran terlebih dahulu.');
      return;
    }
    const success = await generate({ materialContent, subjectCode: selectedSubject, level: selectedLevel, grade: selectedGrade, count: questionCount, bloomLevel });
    if (success) router.push('/questions');
  };

  const handleReset = () => { resetUpload(); resetQuestions(); };

  const isDisabled = isLoading || !materialContent.trim() || !selectedSubject;

  return (
    <div className="mt-8">
      {error && (
        <div className="mb-4 p-4 rounded-xl text-sm text-red-600 flex items-center gap-2"
          style={{ background: '#fef2f2', border: '1px solid #fecaca' }}>
          <span>⚠</span> {error}
        </div>
      )}
      <div className="flex gap-3 justify-end">
        <button
          onClick={handleReset}
          disabled={isLoading}
          className="flex items-center gap-2 px-5 py-3 rounded-xl text-sm font-semibold transition-all disabled:opacity-40"
          style={{ background: 'white', border: '1.5px solid #e2e8f0', color: '#64748b' }}
          onMouseEnter={e => { (e.currentTarget as HTMLElement).style.borderColor = '#cbd5e1'; }}
          onMouseLeave={e => { (e.currentTarget as HTMLElement).style.borderColor = '#e2e8f0'; }}
        >
          <RotateCcw className="w-4 h-4" />
          Reset
        </button>
        <button
          onClick={handleGenerate}
          disabled={isDisabled}
          className="flex items-center gap-2 px-7 py-3 rounded-xl text-sm font-bold text-white transition-all"
          style={{
            background: isDisabled ? '#e2e8f0' : 'linear-gradient(135deg, #4f46e5, #7c3aed)',
            color: isDisabled ? '#94a3b8' : 'white',
            boxShadow: isDisabled ? 'none' : '0 4px 16px rgba(79,70,229,0.3)',
          }}
        >
          {isLoading ? (
            <><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" /> Generating...</>
          ) : (
            <><Zap className="w-4 h-4" /> Generate Soal</>
          )}
        </button>
      </div>
    </div>
  );
}