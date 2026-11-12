'use client';
import Link from 'next/link';
import { Brain } from 'lucide-react';
import { usePathname } from 'next/navigation';

export function Footer() {
  const pathname = usePathname();

  // ── Sembunyikan Footer di halaman login ──
  if (pathname === '/login') return null;

  return (
    <footer style={{ background: '#080810', borderTop: '1px solid rgba(255,255,255,0.07)' }} className="py-16 px-6">
      <div className="container mx-auto max-w-6xl">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-12 mb-12">
          {/* Brand */}
          <div>
            <div className="flex items-center gap-2.5 mb-4">
              <Brain className="w-6 h-6" style={{ color: '#818cf8' }} />
              <span className="text-xl font-black text-white">EduAssist</span>
            </div>
            <p className="text-base leading-relaxed" style={{ color: '#64748b' }}>
              Sistem AI untuk membantu guru Indonesia membuat soal esai berkualitas sesuai Kurikulum Nasional.
            </p>
          </div>
          {/* Nav */}
          <div>
            <p className="text-sm font-bold uppercase tracking-widest mb-5" style={{ color: '#475569' }}>Navigasi</p>
            <ul className="space-y-3">
              {[
                { href: '/', label: 'Beranda' },
                { href: '/upload', label: 'Upload Materi' },
                { href: '/questions', label: 'Generate Soal' },
                { href: '/analyses', label: 'Analisis' },
                { href: '/history', label: 'History' },
              ].map(l => (
                <li key={l.href}>
                  <Link href={l.href} className="text-base transition-colors"
                    style={{ color: '#64748b' }}
                    onMouseEnter={e => (e.currentTarget.style.color = '#a5b4fc')}
                    onMouseLeave={e => (e.currentTarget.style.color = '#64748b')}
                  >
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          {/* Fitur */}
          <div>
            <p className="text-sm font-bold uppercase tracking-widest mb-5" style={{ color: '#475569' }}>Fitur Analisis</p>
            <ul className="space-y-3">
              {[
                'Validasi Taksonomi Bloom',
                'Audit Kesulitan Soal',
                'Deteksi Ambiguitas & Bias',
                'Item Review SNP',
                'Feedback Loop AI',
                'Evaluasi Semantik',
              ].map(f => (
                <li key={f} className="text-base" style={{ color: '#64748b' }}>{f}</li>
              ))}
            </ul>
          </div>
        </div>
        {/* Bottom */}
        <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }} className="pt-8 flex flex-col md:flex-row justify-between items-center gap-3">
          <p className="text-sm" style={{ color: '#475569' }}>© 2025 EduAssist — Untuk meningkatkan kualitas penilaian pendidikan di Indonesia.</p>
          <p className="text-sm" style={{ color: '#334155' }}>Next.js · FastAPI · Qwen AI</p>
        </div>
      </div>
    </footer>
  );
}