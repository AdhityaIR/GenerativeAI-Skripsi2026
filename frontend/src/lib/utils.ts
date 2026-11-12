import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

export function calculateReadTime(wordCount: number): number {
  return Math.ceil(wordCount / 200);
}

export function getBloomColor(level: string): string {
  const colors: Record<string, string> = {
    C1: 'bg-blue-100 text-blue-800 border-blue-300',
    C2: 'bg-green-100 text-green-800 border-green-300',
    C3: 'bg-yellow-100 text-yellow-800 border-yellow-300',
    C4: 'bg-blue-100 text-blue-800 border-blue-300',
    C5: 'bg-orange-100 text-orange-800 border-orange-300',
    C6: 'bg-pink-100 text-pink-800 border-pink-300',
  };
  return colors[level] || 'bg-gray-100 text-gray-800 border-gray-300';
}

export function getDifficultyColor(difficulty: string): string {
  const colors: Record<string, string> = {
    'Rendah': 'text-success',
    'Sedang': 'text-warning',
    'Tinggi': 'text-danger',
  };
  return colors[difficulty] || 'text-gray-500';
}