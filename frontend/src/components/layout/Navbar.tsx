'use client';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion } from 'framer-motion';
import { Brain, Menu, X, LogOut, User } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useAuthStore } from '@/store/useAuthStore';
import { useAppStore } from '@/store/useAppStore';

const navLinks = [
  { href: '/', label: 'Beranda', section: 'home' },
  { href: '/upload', label: 'Upload Materi', section: 'upload' },
  { href: '/questions', label: 'Soal', section: 'questions' },
  { href: '/questions/review', label: 'Review Soal', section: 'questions' },
  { href: '/analyses', label: 'Analisis', section: 'analyses' },
  { href: '/history', label: 'History', section: 'history' },
];

export function Navbar() {
  const pathname = usePathname();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const { isAuthenticated, user, logout } = useAuthStore();
  const { setCurrentSection } = useAppStore();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // ── Sembunyikan Navbar di halaman login — SETELAH semua hooks ──
  if (pathname === '/login') return null;

  const isHomePage = pathname === '/';

  const handleNavClick = (section: string) => {
    setCurrentSection(section);
    setIsMobileMenuOpen(false);
  };

  const headerClass = isHomePage
    ? scrolled
      ? 'bg-[#0a0a0f]/90 backdrop-blur-xl border-b border-white/5 shadow-none'
      : 'bg-transparent'
    : 'bg-white/95 backdrop-blur-md border-b border-gray-100 shadow-sm';

  const logoTextClass = isHomePage ? 'text-white' : 'text-primary';
  const logoIconClass = isHomePage ? 'text-indigo-400' : 'text-secondary';

  const linkClass = (href: string) => {
    const isActive = pathname === href;
    if (isHomePage) {
      return cn(
        'text-sm font-medium transition-colors relative pb-1',
        isActive ? 'text-white font-semibold' : 'text-white/60 hover:text-white'
      );
    }
    return cn(
      'text-sm font-medium transition-colors relative pb-1',
      isActive ? 'text-primary font-semibold' : 'text-gray-600 hover:text-primary'
    );
  };

  return (
    <header className={cn('fixed w-full top-0 z-50 transition-all duration-300', headerClass)}>
      <nav className="container mx-auto px-6 py-4">
        <div className="flex justify-between items-center">

          {/* Logo */}
          <Link href="/" className="flex items-center gap-2.5">
            <Brain className={cn('w-7 h-7', logoIconClass)} />
            <span className={cn('text-xl font-black tracking-tight', logoTextClass)}>EduAssist</span>
          </Link>

          {/* Desktop Nav */}
          <div className="hidden md:flex items-center gap-6">
            <ul className="flex gap-6">
              {navLinks.map((link) => (
                <li key={link.href}>
                  <Link
                    href={link.href}
                    onClick={() => handleNavClick(link.section)}
                    className={linkClass(link.href)}
                  >
                    {link.label}
                    {pathname === link.href && (
                      <motion.div
                        layoutId="navIndicator"
                        className={cn('absolute bottom-0 left-0 w-full h-0.5 rounded', isHomePage ? 'bg-indigo-400' : 'bg-primary')}
                        initial={false}
                        transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                      />
                    )}
                  </Link>
                </li>
              ))}
            </ul>

            {/* Auth */}
            <div className="flex items-center gap-3">
              {isAuthenticated && user && (
                <div className={cn('flex items-center gap-1.5 text-sm', isHomePage ? 'text-white/50' : 'text-gray-500')}>
                  <User className="w-3.5 h-3.5" />
                  <span className="max-w-[120px] truncate">{user.email}</span>
                </div>
              )}
              {isAuthenticated ? (
                <button
                  onClick={logout}
                  className={cn(
                    'flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition-all',
                    isHomePage
                      ? 'bg-white/10 text-white hover:bg-white/15 border border-white/10'
                      : 'bg-gradient-to-r from-primary to-secondary text-white hover:opacity-90'
                  )}
                >
                  <LogOut className="w-3.5 h-3.5" />
                  Logout
                </button>
              ) : (
                <Link
                  href="/login"
                  className="px-4 py-2 bg-gradient-to-r from-indigo-600 to-violet-600 text-white rounded-lg text-sm font-semibold hover:shadow-lg hover:shadow-indigo-500/25 transition-all"
                >
                  Login/Daftar
                </Link>
              )}
            </div>
          </div>

          {/* Mobile toggle */}
          <button
            className={cn('md:hidden', isHomePage ? 'text-white' : 'text-dark')}
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
          >
            {isMobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {/* Mobile menu */}
        {isMobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className={cn(
              'md:hidden mt-4 pb-4 border-t pt-4',
              isHomePage ? 'border-white/10' : 'border-gray-100'
            )}
          >
            <ul className="flex flex-col gap-3">
              {navLinks.map((link) => (
                <li key={link.href}>
                  <Link
                    href={link.href}
                    onClick={() => handleNavClick(link.section)}
                    className={cn(
                      'block py-2 font-medium text-sm',
                      isHomePage
                        ? pathname === link.href ? 'text-white' : 'text-white/60'
                        : pathname === link.href ? 'text-primary' : 'text-gray-600'
                    )}
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
              <li>
                {isAuthenticated ? (
                  <button
                    onClick={() => { logout(); setIsMobileMenuOpen(false); }}
                    className="block py-2 text-red-400 font-medium text-sm"
                  >
                    Logout
                  </button>
                ) : (
                  <Link
                    href="/login"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="block py-2 text-indigo-400 font-medium text-sm"
                  >
                    Login/Daftar
                  </Link>
                )}
              </li>
            </ul>
          </motion.div>
        )}
      </nav>
    </header>
  );
}