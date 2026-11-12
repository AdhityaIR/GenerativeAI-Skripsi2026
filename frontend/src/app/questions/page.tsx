'use client';
import { useAuthGuard } from '@/hooks/useAuthGuard';
import { QuestionsActions } from '@/components/features/questions/QuestionAction';
import { QuestionList } from '@/components/features/questions/QuestionList';
import { QuestionsPagination } from '@/components/features/questions/QuestionPagination';
import { ExportEvaluasiButton } from '@/components/features/questions/ExportEvaluasiButton';
import { useAppStore } from '@/store/useAppStore';

const LEVEL_LABEL: Record<string, string> = {
  sd: 'SD', smp: 'SMP', sma: 'SMA', smk: 'SMK'
};

const BLOOM_LABEL: Record<string, string> = {
  mixed: 'LOTS & HOTS',
  C1: 'C1 - Mengingat',
  C2: 'C2 - Memahami',
  C3: 'C3 - Mengaplikasikan',
  C4: 'C4 - Menganalisis (HOTS)',
  C5: 'C5 - Mengevaluasi (HOTS)',
  C6: 'C6 - Mencipta (HOTS)',
};

export default function QuestionsPage() {
  const { isAuthenticated } = useAuthGuard();
  const { generatedQuestions, selectedLevel, selectedGrade, bloomLevel, selectedSubject } = useAppStore();

  if (!isAuthenticated) return null;

  const levelLabel = LEVEL_LABEL[selectedLevel] || selectedLevel.toUpperCase();
  const bloomLabel = BLOOM_LABEL[bloomLevel] || bloomLevel;

  return (
    <section className="pt-32 pb-20">
      <div className="container mx-auto px-5">
        <div className="text-center mb-15">
          <h2 className="text-4xl font-bold text-dark mb-4">Soal Esai yang Digenerate</h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            {generatedQuestions.length} soal esai {bloomLabel}
            {selectedSubject ? ` · ${selectedSubject}` : ''}
          </p>
        </div>

        <div className="max-w-6xl mx-auto">
          <QuestionsActions />
          <QuestionList />
          <QuestionsPagination />

          {/* Tombol Export Excel — No | Soal | Source Chunk | BLEU-4 | ROUGE-L | Relevansi */}
          {generatedQuestions.length > 0 && (
            <div className="mt-6 flex justify-end">
              <ExportEvaluasiButton questions={generatedQuestions} />
            </div>
          )}
        </div>
      </div>
    </section>
  );
}