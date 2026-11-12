'use client';
import { useState, useEffect } from 'react';
import { Edit2, Save, BarChart2, Clock, BookmarkCheck, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { useAppStore } from '@/store/useAppStore';
import { useRouter } from 'next/navigation';
import { saveSession } from '@/lib/api';

export function QuestionsActions() {
  const router = useRouter();
  const [isEditingAll, setIsEditingAll] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'saved' | 'error'>('idle');

  const {
    generatedQuestions,
    materialContent,
    selectedLevel,
    selectedSubject,
    selectedGrade,
    bloomLevel,
  } = useAppStore();

  // Auto-save ke history saat soal pertama kali muncul
  useEffect(() => {
    if (generatedQuestions.length > 0 && saveStatus === 'idle') {
      handleAutoSave();
    }
  }, [generatedQuestions]);

  const handleAutoSave = async () => {
    if (generatedQuestions.length === 0) return;
    setIsSaving(true);
    try {
      await saveSession({
        subject: selectedSubject || generatedQuestions[0]?.subject || 'Umum',
        subject_code: generatedQuestions[0]?.subject_code || selectedSubject || 'umum',
        level: selectedLevel,
        grade: selectedGrade,
        bloom_level: bloomLevel,
        material_content: materialContent,
        questions: generatedQuestions,
      });
      setSaveStatus('saved');
    } catch (err) {
      console.error('Gagal auto-save:', err);
      setSaveStatus('error');
    } finally {
      setIsSaving(false);
    }
  };

  const handleEditAll = () => setIsEditingAll(!isEditingAll);
  const handleSaveAll = () => setIsEditingAll(false);

  const generateTime = new Date().toLocaleTimeString('id-ID', {
    hour: '2-digit',
    minute: '2-digit',
  });

  return (
    <div className="bg-white rounded-2xl p-6 shadow-card mb-8">
      <div className="flex flex-col md:flex-row justify-between items-center gap-5">

        {/* Info */}
        <div className="flex gap-6 text-gray-600 flex-wrap">
          <span className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-primary" />
            {generatedQuestions.length} soal
          </span>
          <span className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-primary" />
            Generate: {generateTime}
          </span>
          {/* Status auto-save */}
          <span className="flex items-center gap-2 text-sm">
            {isSaving ? (
              <>
                <Loader2 className="w-4 h-4 text-primary animate-spin" />
                <span className="text-gray-400">Menyimpan ke history...</span>
              </>
            ) : saveStatus === 'saved' ? (
              <>
                <BookmarkCheck className="w-4 h-4 text-green-500" />
                <span className="text-green-600">Tersimpan ke history</span>
              </>
            ) : saveStatus === 'error' ? (
              <span className="text-red-400 text-xs">⚠ Gagal simpan history</span>
            ) : null}
          </span>
        </div>

        {/* Controls */}
        <div className="flex gap-4">
          <Button
            variant={isEditingAll ? 'success' : 'secondary'}
            size="sm"
            onClick={isEditingAll ? handleSaveAll : handleEditAll}
          >
            {isEditingAll ? (
              <><Save className="w-4 h-4" /> Simpan Semua</>
            ) : (
              <><Edit2 className="w-4 h-4" /> Edit Semua</>
            )}
          </Button>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => router.push('/analyses')}
          >
            <BarChart2 className="w-4 h-4" />
            Analisis Semua
          </Button>
        </div>
      </div>
    </div>
  );
}