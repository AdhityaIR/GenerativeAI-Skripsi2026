'use client';
import { Edit3, Type, FileText, Clock, BookOpen, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { useAppStore } from '@/store/useAppStore';
import { useQuestions } from '@/hooks/useQuestions';
import { useChapterGenerate } from '@/hooks/useChapterGenerate';
import { ChapterSelector } from '@/components/features/upload/ChapterSelector';
import { useRouter } from 'next/navigation';
import { useState } from 'react';

export function EditorContainer() {
  const router = useRouter();
  const { generate, error } = useQuestions();
  const {
    materialContent,
    setMaterialContent,
    updateEditorStats,
    wordCount,
    paragraphCount,
    readTime,
    selectedLevel,
    selectedSubject,
    selectedGrade,
    questionCount,
    bloomLevel,
    isLoading,
  } = useAppStore();

  // State untuk toggle mode chapter
  const [showChapterMode, setShowChapterMode] = useState(false);

  // Hook chapter generate
  const {
    chapters,
    selectedChapters,
    isDetecting,
    isGenerating,
    error: chapterError,
    detected,
    detectChapters,
    toggleChapter,
    selectAll,
    clearAll,
    generateByChapters,
  } = useChapterGenerate();

  const handleContentChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const content = e.target.value;
    setMaterialContent(content);
    updateEditorStats(content);
    // Reset chapter mode kalau konten berubah
    if (detected) setShowChapterMode(false);
  };

  const handleGenerate = async () => {
    if (!materialContent.trim()) {
      alert('Harap upload materi atau isi konten materi terlebih dahulu.');
      return;
    }
    if (!selectedSubject) {
      alert('Harap pilih mata pelajaran terlebih dahulu.');
      return;
    }
    const success = await generate({
      materialContent,
      subjectCode: selectedSubject,
      level: selectedLevel,
      grade: selectedGrade,
      count: questionCount,
      bloomLevel: bloomLevel === 'mixed' ? 'mixed' : bloomLevel,
    });
    if (success) router.push('/questions');
  };

  const handleDetectChapters = async () => {
    setShowChapterMode(true);
    await detectChapters();
  };

  const isGenerateDisabled = isLoading || !materialContent.trim() || !selectedSubject;
  const hasContent = materialContent.trim().length > 100;

  return (
    <div className="bg-white rounded-2xl p-8 mb-8 border border-gray-light">
      <h3 className="flex items-center gap-3 text-xl font-semibold text-dark mb-2">
        <Edit3 className="w-6 h-6 text-primary" />
        Edit Materi (Opsional)
      </h3>
      <p className="text-gray-600 mb-5 text-sm">
        Tinjau dan edit materi sebelum generate soal
      </p>

      {/* Editor */}
      <div className="mb-5">
        <textarea
          value={materialContent}
          onChange={handleContentChange}
          placeholder="Materi akan muncul di sini setelah upload, atau ketik/paste langsung di sini..."
          className="w-full h-64 px-4 py-3 border-2 border-gray-light rounded-lg focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary/10 resize-none"
        />
      </div>

      {/* Editor Stats */}
      <div className="flex gap-5 text-gray-600 text-sm mb-6">
        <span className="flex items-center gap-2">
          <Type className="w-4 h-4" />
          {wordCount} kata
        </span>
        <span className="flex items-center gap-2">
          <FileText className="w-4 h-4" />
          {paragraphCount} paragraf
        </span>
        <span className="flex items-center gap-2">
          <Clock className="w-4 h-4" />
          Est. waktu baca: {readTime} menit
        </span>
      </div>

      {/* ── CHAPTER MODE ────────────────────────────────── */}
      {hasContent && (
        <div className="mb-6">
          {/* Toggle button */}
          {!showChapterMode ? (
            <button
              onClick={handleDetectChapters}
              disabled={isDetecting}
              className="w-full flex items-center justify-center gap-2.5 py-3 rounded-xl text-sm font-semibold transition-all"
              style={{
                background: '#f8fafc',
                border: '1.5px dashed #c7d2fe',
                color: '#4f46e5',
              }}
              onMouseEnter={e => {
                (e.currentTarget as HTMLElement).style.background = '#eef2ff';
                (e.currentTarget as HTMLElement).style.borderColor = '#a5b4fc';
              }}
              onMouseLeave={e => {
                (e.currentTarget as HTMLElement).style.background = '#f8fafc';
                (e.currentTarget as HTMLElement).style.borderColor = '#c7d2fe';
              }}
            >
              {isDetecting ? (
                <><Loader2 className="w-4 h-4 animate-spin" /> Mendeteksi bab...</>
              ) : (
                <><BookOpen className="w-4 h-4" /> Generate per Bab (Pilih bab yang ingin dibuat soal)</>
              )}
            </button>
          ) : (
            <div>
              {/* Header chapter mode */}
              <div className="flex items-center justify-between mb-2">
                <p className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                  <BookOpen className="w-4 h-4 text-indigo-500" />
                  Mode Generate per Bab
                </p>
                <button
                  onClick={() => setShowChapterMode(false)}
                  className="text-xs text-gray-400 hover:text-gray-600 transition-colors"
                >
                  Tutup
                </button>
              </div>

              {/* Error chapter */}
              {chapterError && (
                <div className="mb-3 p-3 rounded-xl text-xs text-red-600 flex items-center gap-2"
                  style={{ background: '#fef2f2', border: '1px solid #fecaca' }}>
                  ⚠ {chapterError}
                </div>
              )}

              {/* Chapter selector */}
              {detected && chapters.length > 0 && (
                <ChapterSelector
                  chapters={chapters}
                  selectedChapters={selectedChapters}
                  onToggle={toggleChapter}
                  onSelectAll={selectAll}
                  onClearAll={clearAll}
                  onGenerateByChapter={generateByChapters}
                  isLoading={isGenerating}
                />
              )}

              {/* Info kalau tidak ada bab terdeteksi */}
              {detected && chapters.length === 0 && (
                <div className="p-4 rounded-xl text-sm text-gray-500 text-center"
                  style={{ background: '#f8fafc', border: '1px solid #e2e8f0' }}>
                  Tidak dapat mendeteksi struktur bab dari materi ini.
                  Gunakan generate soal biasa di bawah.
                </div>
              )}
            </div>
          )}
        </div>
      )}
      {/* ── END CHAPTER MODE ────────────────────────────── */}

      {/* Error generate biasa */}
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600">
          {error}
        </div>
      )}

      {/* Action Buttons — generate biasa, tidak berubah */}
      <div className="flex gap-5 justify-center">
        <Button
          onClick={handleGenerate}
          disabled={isGenerateDisabled}
          size="lg"
        >
          {isLoading ? 'Generating...' : 'Generate Soal'}
        </Button>
        <Button
          variant="secondary"
          size="lg"
          onClick={() => window.location.reload()}
        >
          Reset
        </Button>
      </div>
    </div>
  );
}