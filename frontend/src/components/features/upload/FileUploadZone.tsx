'use client';
import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, FileText, X, CheckCircle } from 'lucide-react';
import { useUpload } from '@/hooks/useUpload';
import { useAppStore } from '@/store/useAppStore';
import { formatFileSize } from '@/lib/utils';

export function FileUploadZone() {
  const [isDragOver, setIsDragOver] = useState(false);
  const { handleUpload, error, clearError } = useUpload();
  const { uploadedFile, isUploading, uploadProgress, resetUpload } = useAppStore();

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) await handleUpload(acceptedFiles[0]);
  }, [handleUpload]);

  const { getRootProps, getInputProps } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    onDragEnter: () => setIsDragOver(true),
    onDragLeave: () => setIsDragOver(false),
    onDropAccepted: () => setIsDragOver(false),
    onDropRejected: () => setIsDragOver(false),
  });

  return (
    <div className="mb-6">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-base font-bold text-gray-900">Unggah File Materi</h2>
        <span className="text-xs text-gray-400">PDF, DOC, DOCX, TXT · Maks. 50MB</span>
      </div>

      <AnimatePresence mode="wait">
        {!uploadedFile ? (
          <motion.div key="dropzone" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <div {...getRootProps()}>
              <div
                className="relative rounded-2xl cursor-pointer transition-all duration-200 overflow-hidden"
                style={{
                  border: isDragOver ? '2px dashed #4f46e5' : '2px dashed #e2e8f0',
                  background: isDragOver ? '#eef2ff' : 'white',
                  padding: '48px 24px',
                }}
              >
                <input {...getInputProps()} />
                <div className="text-center">
                  <div className="w-14 h-14 rounded-2xl mx-auto mb-4 flex items-center justify-center"
                    style={{ background: isDragOver ? '#e0e7ff' : '#f8fafc' }}>
                    <Upload className="w-7 h-7" style={{ color: isDragOver ? '#4f46e5' : '#94a3b8' }} />
                  </div>
                  <p className="text-base font-semibold text-gray-900 mb-1">
                    {isDragOver ? 'Lepaskan file di sini' : 'Tarik & lepas file di sini'}
                  </p>
                  <p className="text-sm text-gray-400 mb-4">atau</p>
                  <span className="px-5 py-2.5 rounded-xl text-sm font-semibold text-white inline-block"
                    style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)' }}>
                    Pilih File
                  </span>
                </div>
              </div>
            </div>
          </motion.div>
        ) : (
          <motion.div key="file" initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
            <div className="rounded-2xl p-5 flex items-center gap-4"
              style={{ background: '#f0fdf4', border: '1.5px solid #bbf7d0' }}>
              <div className="w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0"
                style={{ background: '#dcfce7' }}>
                <FileText className="w-6 h-6 text-green-600" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-semibold text-gray-900 text-sm truncate">{uploadedFile.name}</p>
                <p className="text-xs text-gray-500 mt-0.5">{formatFileSize(uploadedFile.size)}</p>
              </div>
              <div className="flex items-center gap-3">
                <CheckCircle className="w-5 h-5 text-green-500" />
                <button onClick={resetUpload}
                  className="w-8 h-8 rounded-lg flex items-center justify-center transition-colors hover:bg-red-50">
                  <X className="w-4 h-4 text-gray-400 hover:text-red-500" />
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Progress */}
      {isUploading && (
        <div className="mt-4">
          <div className="flex justify-between text-xs text-gray-500 mb-1.5">
            <span>Mengunggah...</span>
            <span>{uploadProgress}%</span>
          </div>
          <div className="w-full h-1.5 rounded-full overflow-hidden" style={{ background: '#e2e8f0' }}>
            <motion.div className="h-full rounded-full"
              style={{ background: 'linear-gradient(90deg, #4f46e5, #7c3aed)' }}
              initial={{ width: 0 }}
              animate={{ width: `${uploadProgress}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
        </div>
      )}

      {error && (
        <p className="text-sm text-red-500 mt-3 flex items-center gap-1.5">
          <span>⚠</span> {error}
        </p>
      )}
    </div>
  );
}