// Education Level Types
export type EducationLevel = 'sd' | 'smp' | 'sma' | 'smk';
export interface EducationLevelData {
  label: string;
  grades: number[];
}

// Subject Types
export interface Subject {
  code: string;
  name: string;
  bloomFocus: string[];
}

// Bloom Level Types
export type BloomLevel = 'C1' | 'C2' | 'C3' | 'C4' | 'C5' | 'C6';
export interface BloomLevelData {
  label: string;
  description: string;
  verbs: string[];
  focus: string;
}

// Question Types
export interface Question {
  id: string;
  number: number;
  text: string;
  subject: string;
  subject_code: string;
  level: string;
  grade: string;
  bloom_level: string;
  difficulty: string;
  complexity: string;
  word_count: number;
  quality_score: number;
  source_chunk?: string | null;
  created_at: string;
  last_edited?: string | null;
}

// Analysis Types
export interface AnalysisStats {
  avgBloom: BloomLevel;
  avgDifficulty: 'Rendah' | 'Sedang' | 'Tinggi';
  qualityScore: number;
  bloomDistribution: Record<BloomLevel, number>;
  difficultyDistribution: Record<string, number>;
  complexityDistribution: Record<string, number>;
}

// Upload Types
export interface UploadedFile {
  name: string;
  size: number;
  type: string;
  content?: string;
}

// API Response Types
export interface APIResponse<T = any> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
}

// Generate Questions Response
export interface GenerateQuestionsResponse {
  success: boolean;
  questions: Question[];
  message: string;
}

// Auth Types
export interface User {
  id: string;
  email: string;
  name: string;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
}

// Settings Types
export interface Settings {
  selectedLevel: EducationLevel;
  selectedSubject: string;
  selectedGrade: string;
  questionCount: number;
  bloomLevel: BloomLevel | 'mixed';
}