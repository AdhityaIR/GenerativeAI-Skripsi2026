// frontend/src/middleware.ts
// Letakkan di: frontend/src/middleware.ts (sejajar dengan app/)

import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// Halaman yang WAJIB login
const PROTECTED_ROUTES = [
  '/upload',
  '/questions',
  '/questions/review',
  '/analyses',
  '/history',
];

// Halaman yang TIDAK boleh diakses kalau sudah login
const AUTH_ROUTES = ['/login'];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Ambil token dari cookie (bukan localStorage — middleware jalan di server)
  const token = request.cookies.get('token')?.value ||
                request.headers.get('authorization')?.replace('Bearer ', '');

  const isProtected = PROTECTED_ROUTES.some(route =>
    pathname.startsWith(route)
  );
  const isAuthRoute = AUTH_ROUTES.some(route =>
    pathname.startsWith(route)
  );

  // Belum login → coba akses halaman protected → redirect ke login
  if (isProtected && !token) {
    const loginUrl = new URL('/login', request.url);
    loginUrl.searchParams.set('redirect', pathname);
    return NextResponse.redirect(loginUrl);
  }

  // Sudah login → coba akses /login → redirect ke beranda
  if (isAuthRoute && token) {
    return NextResponse.redirect(new URL('/', request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    '/upload/:path*',
    '/questions/:path*',
    '/analyses/:path*',
    '/history/:path*',
    '/login',
  ],
};