import { create } from 'zustand';
import { Question, UploadedFile, EducationLevel, BloomLevel } from '@/types';

interface AppState {
  // Navigation
  currentSection: string;
  currentAnalysisTab: string;
  
  // Upload State
  uploadedFile: UploadedFile | null;
  materialContent: string;
  isUploading: boolean;
  uploadProgress: number;
  
  // Questions State
  generatedQuestions: Question[];
  currentPage: number;
  questionsPerPage: number;
  isLoading: boolean;
  
  // Settings
  selectedLevel: EducationLevel;
  selectedSubject: string;
  selectedGrade: string;
  questionCount: number;
  bloomLevel: BloomLevel | 'mixed';
  
  // Editor Stats
  wordCount: number;
  paragraphCount: number;
  readTime: number;
  
  // Actions
  setCurrentSection: (section: string) => void;
  setCurrentAnalysisTab: (tab: string) => void;
  setUploadedFile: (file: UploadedFile | null) => void;
  setMaterialContent: (content: string) => void;
  setIsUploading: (uploading: boolean) => void;
  setUploadProgress: (progress: number) => void;
  setGeneratedQuestions: (questions: Question[]) => void;
  setCurrentPage: (page: number) => void;
  setLoading: (loading: boolean) => void;
  setSettings: (settings: Partial<AppState>) => void;
  updateEditorStats: (content: string) => void;
  resetUpload: () => void;
  resetQuestions: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Initial State
  currentSection: 'home',
  currentAnalysisTab: 'bloom',
  uploadedFile: null,
  materialContent: '',
  isUploading: false,
  uploadProgress: 0,
  generatedQuestions: [],
  currentPage: 1,
  questionsPerPage: 6,
  isLoading: false,
  selectedLevel: 'sma',
  selectedSubject: '',
  selectedGrade: '10',
  questionCount: 10,
  bloomLevel: 'mixed',
  wordCount: 0,
  paragraphCount: 0,
  readTime: 0,
  
  // Actions
  setCurrentSection: (section) => set({ currentSection: section }),
  setCurrentAnalysisTab: (tab) => set({ currentAnalysisTab: tab }),
  setUploadedFile: (file) => set({ uploadedFile: file }),
  setMaterialContent: (content) => set({ materialContent: content }),
  setIsUploading: (uploading) => set({ isUploading: uploading }),
  setUploadProgress: (progress) => set({ uploadProgress: progress }),
  setGeneratedQuestions: (questions) => set({ generatedQuestions: questions }),
  setCurrentPage: (page) => set({ currentPage: page }),
  setLoading: (loading) => set({ isLoading: loading }),
  
  setSettings: (settings) => set(settings),
  
  updateEditorStats: (content) => {
    const text = content.replace(/<[^>]*>/g, '');
    const words = text.trim().split(/\s+/).filter(word => word.length > 0);
    const paragraphs = text.split('\n').filter(p => p.trim().length > 0);
    const readTime = Math.ceil(words.length / 200);
    
    set({
      wordCount: words.length,
      paragraphCount: paragraphs.length,
      readTime: readTime,
    });
  },
  
  resetUpload: () => set({
    uploadedFile: null,
    materialContent: '',
    isUploading: false,
    uploadProgress: 0,
    selectedSubject: '',
    wordCount: 0,
    paragraphCount: 0,
    readTime: 0,
  }),
  
  resetQuestions: () => set({
    generatedQuestions: [],
    currentPage: 1,
  }),
}));