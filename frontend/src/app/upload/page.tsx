'use client';

import { useAuthGuard } from '@/hooks/useAuthGuard';
import { FileUploadZone } from '@/components/features/upload/FileUploadZone';
import { MaterialSettings } from '@/components/features/upload/MaterialSettings';
import { EditorContainer } from '@/components/features/upload/EditorContainer';

export default function UploadPage() {
  const { isAuthenticated } = useAuthGuard();
  if (!isAuthenticated) return null;

  return (
    <section className="pt-32 pb-20">
      <div className="container mx-auto px-5">
        {/* Section Title */}
        <div className="text-center mb-15">
          <h2 className="text-4xl font-bold text-dark mb-4">Upload Materi Pembelajaran</h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Unggah materi Anda (PDF/DOC/TXT maks. 50MB) untuk digenerate menjadi soal esai. Pastikan file Anda sudah siap dan sesuai dengan format yang didukung. Setelah diunggah, Anda dapat mengatur preferensi soal dan melihat hasilnya secara langsung.
          </p>
        </div>
        
        {/* Upload Components */}
        <div className="max-w-4xl mx-auto">
          <FileUploadZone />
          <MaterialSettings />
          <EditorContainer />
        </div>
      </div>
    </section>
  );
}