'use client';

import { useEffect } from 'react';
import { Settings, BookOpen, GraduationCap, Hash, Brain } from 'lucide-react';
import { Select } from '@/components/ui/Select';
import { useAppStore } from '@/store/useAppStore';
import { EDUCATION_LEVELS, SUBJECTS_BY_LEVEL, BLOOM_LEVELS, QUESTION_COUNTS } from '@/lib/constants';

export function MaterialSettings() {
  const {
    selectedLevel,
    selectedSubject,
    selectedGrade,
    questionCount,
    bloomLevel,
    setSettings,
  } = useAppStore();
  
  // Generate level options
  const levelOptions = Object.entries(EDUCATION_LEVELS).map(([code, data]) => ({
    value: code,
    label: data.label,
  }));
  
  // Generate subject options
  const subjectOptions = selectedLevel
    ? SUBJECTS_BY_LEVEL[selectedLevel].map((subject) => ({
        value: subject.code,
        label: subject.name,
      }))
    : [];
  
  // Generate grade options
  const gradeOptions = selectedLevel
    ? EDUCATION_LEVELS[selectedLevel].grades.map((grade) => ({
        value: grade.toString(),
        label: `Kelas ${grade}`,
      }))
    : [];
  
  // Generate count options
  const countOptions = QUESTION_COUNTS.map((count) => ({
    value: count.toString(),
    label: `${count} Soal`,
  }));
  
  // Generate bloom options
  const bloomOptions = [
    { value: 'mixed', label: 'Campuran (C1-C6)' },
    ...Object.entries(BLOOM_LEVELS).map(([code, data]) => ({
      value: code,
      label: data.label,
    })),
  ];
  
  return (
    <div className="bg-light rounded-2xl p-8 mb-8">
      <h3 className="flex items-center gap-3 text-xl font-semibold text-dark mb-6">
        <Settings className="w-6 h-6 text-primary" />
        Pengaturan Materi
      </h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {/* Education Level */}
        <Select
          label={
            <span className="flex items-center gap-2">
              <GraduationCap className="w-4 h-4" />
              Jenjang
            </span>
          }
          options={levelOptions}
          value={selectedLevel}
          onChange={(e) => setSettings({ selectedLevel: e.target.value as any, selectedSubject: '' })}
        />
        
        {/* Subject */}
        <Select
          label={
            <span className="flex items-center gap-2">
              <BookOpen className="w-4 h-4" />
              Mata Pelajaran
            </span>
          }
          options={[{ value: '', label: 'Pilih Mata Pelajaran' }, ...subjectOptions]}
          value={selectedSubject}
          onChange={(e) => setSettings({ selectedSubject: e.target.value })}
          disabled={!selectedLevel}
        />
        
        {/* Grade */}
        <Select
          label={
            <span className="flex items-center gap-2">
              <Hash className="w-4 h-4" />
              Kelas
            </span>
          }
          options={[{ value: '', label: 'Pilih Kelas' }, ...gradeOptions]}
          value={selectedGrade}
          onChange={(e) => setSettings({ selectedGrade: e.target.value })}
          disabled={!selectedLevel}
        />
        
        {/* Question Count */}
        <Select
          label={
            <span className="flex items-center gap-2">
              <Hash className="w-4 h-4" />
              Jumlah Soal
            </span>
          }
          options={countOptions}
          value={questionCount.toString()}
          onChange={(e) => setSettings({ questionCount: parseInt(e.target.value) })}
        />
        
        {/* Bloom Level */}
        <Select
          label={
            <span className="flex items-center gap-2">
              <Brain className="w-4 h-4" />
              Level Kognitif
            </span>
          }
          options={bloomOptions}
          value={bloomLevel}
          onChange={(e) => setSettings({ bloomLevel: e.target.value as any })}
        />
      </div>
    </div>
  );
}