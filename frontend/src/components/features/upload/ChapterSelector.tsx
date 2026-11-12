'use client';
import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BookOpen, ChevronDown, ChevronUp, Check, Loader2, Sparkles } from 'lucide-react';

interface Chapter {
  number: number;
  title: string;
  word_count: number;
  page_hint: string | null;
  preview: string;
}

interface ChapterSelectorProps {
  chapters: Chapter[];
  selectedChapters: number[];
  onToggle: (num: number) => void;
  onSelectAll: () => void;
  onClearAll: () => void;
  onGenerateByChapter: () => void;
  isLoading: boolean;
}

export function ChapterSelector({
  chapters,
  selectedChapters,
  onToggle,
  onSelectAll,
  onClearAll,
  onGenerateByChapter,
  isLoading,
}: ChapterSelectorProps) {
  const [expandedChapter, setExpandedChapter] = useState<number | null>(null);

  if (!chapters || chapters.length === 0) return null;

  const allSelected = selectedChapters.length === chapters.length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="mt-6 rounded-2xl overflow-hidden"
      style={{ border: '1.5px solid #e2e8f0', background: 'white' }}
    >
      {/* Header */}
      <div className="px-6 py-4 flex items-center justify-between"
        style={{ borderBottom: '1px solid #f1f5f9', background: '#fafafa' }}>
        <div className="flex items-center gap-2.5">
          <BookOpen className="w-5 h-5 text-indigo-500" />
          <div>
            <p className="font-bold text-gray-900 text-sm">Pilih Bab untuk Generate Soal</p>
            <p className="text-xs text-gray-400 mt-0.5">{chapters.length} bab terdeteksi · {selectedChapters.length} dipilih</p>
          </div>
        </div>
        <div className="flex gap-2">
          <button onClick={allSelected ? onClearAll : onSelectAll}
            className="text-xs font-semibold px-3 py-1.5 rounded-lg transition-colors"
            style={{ background: '#f1f5f9', color: '#475569' }}>
            {allSelected ? 'Batal Semua' : 'Pilih Semua'}
          </button>
        </div>
      </div>

      {/* Chapter list */}
      <div className="divide-y divide-gray-50">
        {chapters.map((ch) => {
          const isSelected = selectedChapters.includes(ch.number);
          const isExpanded = expandedChapter === ch.number;

          return (
            <div key={ch.number}>
              <div
                className="flex items-center gap-3 px-6 py-3.5 cursor-pointer transition-colors"
                style={{ background: isSelected ? '#eef2ff' : 'white' }}
                onMouseEnter={e => { if (!isSelected) (e.currentTarget as HTMLElement).style.background = '#f8fafc'; }}
                onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = isSelected ? '#eef2ff' : 'white'; }}
              >
                {/* Checkbox */}
                <button
                  onClick={() => onToggle(ch.number)}
                  className="w-5 h-5 rounded-md flex items-center justify-center flex-shrink-0 transition-all"
                  style={{
                    background: isSelected ? '#4f46e5' : 'white',
                    border: isSelected ? '2px solid #4f46e5' : '2px solid #cbd5e1',
                  }}
                >
                  {isSelected && <Check className="w-3 h-3 text-white" strokeWidth={3} />}
                </button>

                {/* Info */}
                <div className="flex-1 min-w-0" onClick={() => onToggle(ch.number)}>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-bold px-2 py-0.5 rounded-md"
                      style={{ background: isSelected ? '#e0e7ff' : '#f1f5f9', color: isSelected ? '#4f46e5' : '#94a3b8' }}>
                      Bab {ch.number}
                    </span>
                    <p className="text-sm font-semibold text-gray-800 truncate">{ch.title}</p>
                  </div>
                  <div className="flex items-center gap-3 mt-0.5">
                    <span className="text-xs text-gray-400">{ch.word_count.toLocaleString()} kata</span>
                    {ch.page_hint && <span className="text-xs text-gray-400">{ch.page_hint}</span>}
                  </div>
                </div>

                {/* Expand preview */}
                <button
                  onClick={() => setExpandedChapter(isExpanded ? null : ch.number)}
                  className="p-1 rounded-lg text-gray-400 hover:text-gray-600 transition-colors flex-shrink-0"
                >
                  {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                </button>
              </div>

              {/* Preview expanded */}
              <AnimatePresence>
                {isExpanded && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <div className="px-6 pb-4 pt-1 ml-8">
                      <p className="text-xs leading-relaxed text-gray-500 italic">
                        "{ch.preview}"
                      </p>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}
      </div>

      {/* Footer — Generate button */}
      <div className="px-6 py-4" style={{ borderTop: '1px solid #f1f5f9', background: '#fafafa' }}>
        {selectedChapters.length === 0 ? (
          <p className="text-xs text-center text-gray-400">Pilih minimal 1 bab untuk generate soal per bab</p>
        ) : (
          <div className="flex items-center justify-between">
            <p className="text-xs text-gray-500">
              Soal akan tersebar merata dari <span className="font-semibold text-indigo-600">{selectedChapters.length} bab</span> yang dipilih
            </p>
            <button
              onClick={onGenerateByChapter}
              disabled={isLoading}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-bold text-white transition-all disabled:opacity-50"
              style={{
                background: 'linear-gradient(135deg, #4f46e5, #7c3aed)',
                boxShadow: '0 4px 14px rgba(79,70,229,0.3)',
              }}
            >
              {isLoading
                ? <><Loader2 className="w-4 h-4 animate-spin" /> Generating...</>
                : <><Sparkles className="w-4 h-4" /> Generate per Bab</>
              }
            </button>
          </div>
        )}
      </div>
    </motion.div>
  );
}