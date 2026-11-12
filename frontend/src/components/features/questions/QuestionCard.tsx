'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { Edit2, Trash2 } from 'lucide-react';
import { Card } from '@/components/ui/Card';
import { Question } from '@/types';
import { getBloomColor } from '@/lib/utils';
import { useQuestions } from '@/hooks/useQuestions';

interface QuestionCardProps {
  question: Question;
}

export function QuestionCard({ question }: QuestionCardProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState(question.text);
  const { updateQuestion, deleteQuestion } = useQuestions();
  
  const handleSave = () => {
    updateQuestion(question.id, editedText);
    setIsEditing(false);
  };
  
  const handleDelete = () => {
    if (confirm('Apakah Anda yakin ingin menghapus soal ini?')) {
      deleteQuestion(question.id);
    }
  };
  
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -5 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="p-6 border-l-4 border-l-primary">
        {/* Header */}
        <div className="flex justify-between items-center mb-4">
          <span className="font-bold text-primary text-lg">Soal #{question.number}</span>
          <div className="flex gap-2">
            <button
              onClick={() => setIsEditing(!isEditing)}
              className="text-warning hover:bg-warning/10 p-2 rounded-lg transition-colors"
              title="Edit Soal"
            >
              <Edit2 className="w-4 h-4" />
            </button>
            <button
              onClick={handleDelete}
              className="text-danger hover:bg-danger/10 p-2 rounded-lg transition-colors"
              title="Hapus Soal"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </div>
        </div>
        
        {/* Content */}
        {isEditing ? (
          <textarea
            value={editedText}
            onChange={(e) => setEditedText(e.target.value)}
            onBlur={handleSave}
            className="w-full p-3 border-2 border-primary rounded-lg focus:outline-none min-h-[100px]"
            autoFocus
          />
        ) : (
          <p className="text-dark leading-relaxed min-h-[100px]">{question.text}</p>
        )}
        
        {/* Meta */}
        <div className="flex gap-4 mt-4 text-sm text-gray-600">
          <span className={`px-3 py-1 rounded-full text-xs font-medium border ${getBloomColor(question.bloomLevel)}`}>
            {question.bloomLevel}
          </span>
          <span className="px-3 py-1 rounded-full text-xs font-medium bg-gray-100">
            {question.difficulty}
          </span>
          <span className="px-3 py-1 rounded-full text-xs font-medium bg-gray-100">
            {question.subject}
          </span>
        </div>
      </Card>
    </motion.div>
  );
}