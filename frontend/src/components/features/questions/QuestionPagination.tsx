'use client';

import { ChevronLeft, ChevronRight } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { useAppStore } from '@/store/useAppStore';

export function QuestionsPagination() {
  const { generatedQuestions, currentPage, questionsPerPage, setCurrentPage } = useAppStore();
  
  const totalPages = Math.ceil(generatedQuestions.length / questionsPerPage);
  
  if (totalPages <= 1) return null;
  
  return (
    <div className="flex justify-center items-center gap-8 mt-10">
      <Button
        variant="secondary"
        size="sm"
        onClick={() => setCurrentPage(currentPage - 1)}
        disabled={currentPage === 1}
      >
        <ChevronLeft className="w-4 h-4" />
        Sebelumnya
      </Button>
      
      <span className="font-medium text-dark">
        Halaman {currentPage} dari {totalPages}
      </span>
      
      <Button
        variant="secondary"
        size="sm"
        onClick={() => setCurrentPage(currentPage + 1)}
        disabled={currentPage === totalPages}
      >
        Selanjutnya
        <ChevronRight className="w-4 h-4" />
      </Button>
    </div>
  );
}