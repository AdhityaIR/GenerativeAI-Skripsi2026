'use client';

import { useEffect } from 'react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { AlertTriangle } from 'lucide-react';

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);
  
  return (
    <div className="min-h-screen flex items-center justify-center pt-20">
      <Card className="p-8 max-w-md mx-auto text-center">
        <AlertTriangle className="w-16 h-16 text-warning mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-dark mb-2">Terjadi Kesalahan</h2>
        <p className="text-gray-600 mb-6">{error.message || 'Terjadi kesalahan tidak terduga'}</p>
        <Button onClick={reset}>Coba Lagi</Button>
      </Card>
    </div>
  );
}