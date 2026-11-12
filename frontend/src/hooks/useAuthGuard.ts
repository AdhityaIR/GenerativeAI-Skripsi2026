'use client';
import { useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { useAuthStore } from '@/store/useAuthStore';

export function useAuthGuard() {
  const router = useRouter();
  const pathname = usePathname();
  const { isAuthenticated, checkAuth } = useAuthStore();

  useEffect(() => {
    const isValid = checkAuth();
    if (!isValid) {
      router.replace(`/login?redirect=${encodeURIComponent(pathname)}`);
    }
  }, []);

  return { isAuthenticated };
}