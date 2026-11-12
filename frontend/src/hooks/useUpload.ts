import { useState } from 'react';
import { useAppStore } from '@/store/useAppStore';
import { uploadFile } from '@/lib/api';
import { VALID_FILE_TYPES, MAX_FILE_SIZE } from '@/lib/constants';

export function useUpload() {
  const [error, setError] = useState<string | null>(null);
  const {
    setUploadedFile,
    setMaterialContent,
    setIsUploading,
    setUploadProgress,
    updateEditorStats,
  } = useAppStore();

  const validateFile = (file: File): boolean => {
    const isValidType = VALID_FILE_TYPES.includes(file.type) ||
      file.name.match(/\.(pdf|doc|docx|txt)$/i);
    if (!isValidType) {
      setError('Format file tidak didukung. Harap upload PDF, DOC, DOCX, atau TXT.');
      return false;
    }
    if (file.size > MAX_FILE_SIZE) {
      setError('Ukuran file terlalu besar. Maksimal 50MB.');
      return false;
    }
    return true;
  };

  const handleUpload = async (file: File): Promise<boolean> => {
    if (!validateFile(file)) return false;

    try {
      setIsUploading(true);
      setError(null);
      setUploadProgress(10);

      const response = await uploadFile(file);

      setUploadProgress(100);

      setUploadedFile({
        name: file.name,
        size: file.size,
        type: file.type,
      });

      if (response.extracted_text) {
        setMaterialContent(response.extracted_text);
        updateEditorStats(response.extracted_text); // ← update stats setelah upload
      } else {
        setError('Gagal mengekstrak teks dari file.');
        return false;
      }

      return true;
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Gagal mengunggah file';
      setError(msg);
      return false;
    } finally {
      setIsUploading(false);
    }
  };

  return {
    handleUpload,
    error,
    clearError: () => setError(null),
  };
}