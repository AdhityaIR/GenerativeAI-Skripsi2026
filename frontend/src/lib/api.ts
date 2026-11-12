import axios from 'axios';
import { GenerateQuestionsResponse, Question } from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor — tambahkan JWT token ke setiap request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor — log error
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// ── Generate Questions ────────────────────────────────────────────────────────
export const generateQuestions = async (data: {
  materialContent: string;
  subjectCode: string;
  level: string;
  grade: string;
  count: number;
  bloomLevel: string;
}): Promise<GenerateQuestionsResponse> => {
  const payload = {
    material_content: data.materialContent,
    subject_code: data.subjectCode,
    level: data.level,
    grade: String(data.grade),
    count: data.count,
    bloom_level: data.bloomLevel,
  };
  const response = await api.post('/questions/generate', payload);
  return response.data;
};

// ── Analyze Questions ─────────────────────────────────────────────────────────
export const analyzeQuestions = async (
  questions: Question[],
  materialContent: string = ''
): Promise<any> => {
  const payload = {
    questions: questions.map((q) => ({
      id: q.id || String(Math.random()),
      number: Number(q.number) || 0,
      text: q.text || '',
      subject: q.subject || '',
      subject_code: q.subject_code || (q as any).subjectCode || '',
      level: q.level || 'sma',
      grade: String(q.grade || '10'),
      bloom_level: q.bloom_level || (q as any).bloomLevel || 'C3',
      difficulty: q.difficulty || 'Sedang',
      complexity: q.complexity || 'Menengah',
      word_count: Number(q.word_count || (q as any).wordCount || 0),
      quality_score: Number(q.quality_score || (q as any).qualityScore || 80),
    })),
    material_content: materialContent,
  };
  const response = await api.post('/analysis/batch', payload);
  return response.data;
};

// ── Upload File ───────────────────────────────────────────────────────────────
export const uploadFile = async (file: File): Promise<any> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// ── History / Sessions ────────────────────────────────────────────────────────
export const saveSession = async (data: {
  subject: string;
  subject_code: string;
  level: string;
  grade: string;
  bloom_level: string;
  material_content: string;
  questions: any[];
}): Promise<any> => {
  const response = await api.post('/history/sessions', data);
  return response.data;
};

export const getSessions = async (limit = 20, offset = 0): Promise<any> => {
  const response = await api.get(`/history/sessions?limit=${limit}&offset=${offset}`);
  return response.data;
};

export const getSessionDetail = async (sessionId: number): Promise<any> => {
  const response = await api.get(`/history/sessions/${sessionId}`);
  return response.data;
};

export const deleteSession = async (sessionId: number): Promise<any> => {
  const response = await api.delete(`/history/sessions/${sessionId}`);
  return response.data;
};

export const getHistoryStats = async (): Promise<any> => {
  const response = await api.get('/history/sessions/stats/summary');
  return response.data;
};

// ── Save Review Session to History ───────────────────────────────────────────
export const saveReviewSession = async (data: {
  questions: any[];
  source_type: 'manual' | 'file';
  file_name?: string;
}): Promise<any> => {
  const response = await api.post('/history/sessions', {
    ...data,
    subject: 'Review Soal Guru',
    subject_code: 'review',
    level: 'manual',
    grade: '0',
    bloom_level: 'mixed',
    material_content: '',
  });
  return response.data;
};

export default api;

// ── Types ─────────────────────────────────────────────────────────────────────
export type RevisionSuggestion = {
  severity: 'minor' | 'major';
  instruction: string;
  revised_question: string;
  new_bloom_level: string;
  pedagogical_rationale: string;
  metrics?: {
    bleu4: number;
    rouge_l: number;
    change_level: 'minor' | 'moderate' | 'major';
  };
};

export type ManualReviewResponse = {
  current_bloom_level: string;
  confidence_score: number;
  cognitive_weight_assessment: string;
  quality_issues: string[];
  revision_suggestions: RevisionSuggestion[];
  scores?: {
    overall_quality: number;
    bloom_alignment: number;
    linguistic_clarity: number;
  };
};

// ── Review soal manual (teks) ─────────────────────────────────────────────────
export const reviewManualQuestion = async (
  questionText: string,
  questionType: string
): Promise<ManualReviewResponse> => {
  const response = await api.post('/questions/review', {
    question_text: questionText,
    question_type: questionType,
  });
  return response.data;
};

// ── Upload file → ekstrak teks mentah ────────────────────────────────────────
export const uploadAndExtractQuestions = async (file: File): Promise<string> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data.extracted_text || '';
};

// ── AI Parse Soal dari Teks Ekstraksi File ────────────────────────────────────
// Dikirim ke /questions/parse-from-file → AI (Qwen) identifikasi soal
// Support semua format: bernomor, tidak bernomor, PG, Essay, Isian, campur
export type ParsedQuestionItem = {
  text: string;
  type: 'essay' | 'pg' | 'isian';
};

export type ParseFromFileResponse = {
  success: boolean;
  questions: ParsedQuestionItem[];
  total_found: number;
  notes?: string;
  message: string;
};

export const parseQuestionsFromFile = async (
  extractedText: string
): Promise<ParseFromFileResponse> => {
  const response = await api.post('/questions/parse-from-file', {
    extracted_text: extractedText,
  });
  return response.data;
};

// ── Tambahkan di frontend/src/lib/api.ts (bagian paling bawah) ───────────────

export type ExportQuestionItem = {
  number: number;
  text: string;
  bloom_level?: string;
  difficulty?: string;
  source_chunk?: string | null;
};

export type ExportRequest = {
  questions: ExportQuestionItem[];
  session_title?: string;
  subject?: string;
  level?: string;
  grade?: string;
};

export const exportSoalEvaluasi = async (data: ExportRequest): Promise<void> => {
  const response = await api.post('/export/soal-evaluasi', data, {
    responseType: 'blob',
  });

  const url = URL.createObjectURL(new Blob([response.data]));
  const a = document.createElement('a');
  a.href = url;
  a.download = `evaluasi_soal_${data.session_title || 'export'}.xlsx`.replace(/\s/g, '_');
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
};