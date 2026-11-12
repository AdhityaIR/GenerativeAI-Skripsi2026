'use client';

import { useAppStore } from '@/store/useAppStore';
import { QuestionCard } from './QuestionCard';

export function QuestionList() {
  const { generatedQuestions, currentPage, questionsPerPage } = useAppStore();
  
  const startIndex = (currentPage - 1) * questionsPerPage;
  const endIndex = startIndex + questionsPerPage;
  const pageQuestions = generatedQuestions.slice(startIndex, endIndex);
  
  if (generatedQuestions.length === 0) {
    return (
      <div className="text-center py-20">
        <p className="text-gray-600">Belum ada soal yang digenerate.</p>
      </div>
    );
  }
  
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-10">
      {pageQuestions.map((question) => (
        <QuestionCard key={question.id} question={question} />
      ))}
    </div>
  );
}