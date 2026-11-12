'use client';
import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles, Brain, BarChart3, CheckCircle2, BookOpen, Zap, Shield } from 'lucide-react';
import { useRouter } from 'next/navigation';

const floatingCards = [
  { icon: Brain, label: 'Validasi Bloom', value: 'C1–C6', color: '#818cf8', bg: '#818cf820', angle: -60 },
  { icon: BarChart3, label: 'Skor Kualitas', value: '94%', color: '#34d399', bg: '#34d39920', angle: 30 },
  { icon: CheckCircle2, label: 'SNP Grade', value: 'Grade A', color: '#fbbf24', bg: '#fbbf2420', angle: 120 },
  { icon: BookOpen, label: 'Total Soal', value: 'LOTS & HOTS', color: '#f472b6', bg: '#f472b620', angle: 210 },
];

export function HeroSection() {
  const router = useRouter();
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const resize = () => {
      canvas.width = canvas.offsetWidth;
      canvas.height = canvas.offsetHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    const particles: { x: number; y: number; vx: number; vy: number; r: number; alpha: number }[] = [];
    for (let i = 0; i < 50; i++) {
      particles.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.3,
        vy: (Math.random() - 0.5) * 0.3,
        r: Math.random() * 1.5 + 0.5,
        alpha: Math.random() * 0.3 + 0.1,
      });
    }

    let animId: number;
    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      particles.forEach(p => {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0) p.x = canvas.width;
        if (p.x > canvas.width) p.x = 0;
        if (p.y < 0) p.y = canvas.height;
        if (p.y > canvas.height) p.y = 0;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(129,140,248,${p.alpha})`;
        ctx.fill();
      });
      particles.forEach((p, i) => {
        particles.slice(i + 1).forEach(q => {
          const d = Math.hypot(p.x - q.x, p.y - q.y);
          if (d < 120) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y);
            ctx.strokeStyle = `rgba(129,140,248,${0.08 * (1 - d / 120)})`;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        });
      });
      animId = requestAnimationFrame(draw);
    };
    draw();
    return () => { cancelAnimationFrame(animId); window.removeEventListener('resize', resize); };
  }, []);

  return (
    <section className="relative min-h-screen flex items-center overflow-hidden" style={{ background: 'radial-gradient(ellipse at 20% 50%, #1e1b4b 0%, #0a0a0f 50%, #0f0a1e 100%)' }}>
      <canvas ref={canvasRef} className="absolute inset-0 w-full h-full" />

      {/* Orbs */}
      <div className="absolute top-1/3 left-1/3 w-[500px] h-[500px] rounded-full pointer-events-none" style={{ background: 'radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 70%)' }} />
      <div className="absolute bottom-1/4 right-1/4 w-[400px] h-[400px] rounded-full pointer-events-none" style={{ background: 'radial-gradient(circle, rgba(139,92,246,0.10) 0%, transparent 70%)' }} />

      <div className="relative z-10 container mx-auto px-6 pt-28 pb-20">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-20 items-center">

          {/* LEFT */}
          <div>
            <motion.div initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.7 }}>

              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full mb-8 text-sm font-medium"
                style={{ background: 'rgba(99,102,241,0.15)', border: '1px solid rgba(99,102,241,0.3)', color: '#a5b4fc' }}>
                <Sparkles className="w-3.5 h-3.5" />
                Qwen AI · Chain-of-Thought Prompting
              </div>

              <h1 className="font-black leading-[1.05] mb-6 tracking-tight" style={{ fontSize: 'clamp(2.8rem, 5vw, 4rem)' }}>
                <span className="text-white">Transformasi</span>
                <br />
                <span style={{ background: 'linear-gradient(135deg, #818cf8 0%, #c084fc 50%, #e879f9 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                  Materi Jadi
                </span>
                <br />
                <span className="text-white">Soal Berkualitas</span>
              </h1>

              <p className="text-lg leading-relaxed mb-10 max-w-md" style={{ color: '#cbd5e1' }}>
                Upload materi pembelajaran, dapatkan soal esai LOTS & HOTS secara otomatis dengan analisis berbasis Kurikulum Nasional.
              </p>

              <div className="flex flex-wrap gap-3 mb-14">
                <motion.button
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.97 }}
                  onClick={() => router.push('/upload')}
                  className="inline-flex items-center gap-2.5 px-7 py-3.5 rounded-xl font-semibold text-white text-sm transition-all"
                  style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)', boxShadow: '0 0 30px rgba(99,102,241,0.35)' }}
                >
                  Mulai Sekarang <ArrowRight className="w-4 h-4" />
                </motion.button>
                <motion.button
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.97 }}
                  onClick={() => router.push('/login')}
                  className="inline-flex items-center gap-2.5 px-7 py-3.5 rounded-xl font-semibold text-sm transition-all"
                  style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.12)', color: '#e2e8f0' }}
                >
                  Lihat Fitur
                </motion.button>
              </div>

              {/* Stats */}
              <div className="flex gap-10">
                {[
                  { value: '~', label: 'Dimensi Analisis' },
                  { value: 'C1–C6', label: 'Taksonomi Bloom' },
                  { value: '4', label: 'Jenjang Sekolah' },
                ].map((s, i) => (
                  <motion.div key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 + i * 0.1 }}>
                    <p className="text-2xl font-black text-white">{s.value}</p>
                    <p className="text-xs mt-0.5" style={{ color: '#94a3b8' }}>{s.label}</p>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          </div>

          {/* RIGHT — Floating cards */}
          <div className="relative h-[460px] hidden lg:block">
            {/* Central orb */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2">
              <motion.div animate={{ rotate: 360 }} transition={{ duration: 25, repeat: Infinity, ease: 'linear' }}
                className="w-40 h-40 rounded-full flex items-center justify-center"
                style={{ border: '1px solid rgba(99,102,241,0.2)' }}>
                <motion.div animate={{ rotate: -360 }} transition={{ duration: 25, repeat: Infinity, ease: 'linear' }}
                  className="w-28 h-28 rounded-full flex items-center justify-center"
                  style={{ border: '1px solid rgba(139,92,246,0.25)' }}>
                  <div className="w-16 h-16 rounded-full flex items-center justify-center"
                    style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)', boxShadow: '0 0 40px rgba(99,102,241,0.4)' }}>
                    <Zap className="w-8 h-8 text-white" />
                  </div>
                </motion.div>
              </motion.div>
            </div>

            {/* Floating cards */}
            {floatingCards.map((card, i) => {
              const rad = (card.angle * Math.PI) / 180;
              const rx = 155, ry = 130;
              const cx = 50 + Math.cos(rad) * rx / 4.5;
              const cy = 50 + Math.sin(rad) * ry / 3.5;
              return (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, scale: 0.6 }}
                  animate={{ opacity: 1, scale: 1, y: [0, -10, 0] }}
                  transition={{
                    opacity: { delay: i * 0.15, duration: 0.5 },
                    scale: { delay: i * 0.15, duration: 0.5 },
                    y: { delay: i * 0.15, duration: 3.5 + i * 0.3, repeat: Infinity, ease: 'easeInOut' },
                  }}
                  style={{ position: 'absolute', left: `${cx}%`, top: `${cy}%`, transform: 'translate(-50%,-50%)' }}
                >
                  <div className="rounded-2xl p-4 min-w-[140px]"
                    style={{ background: 'rgba(15,15,30,0.85)', border: '1px solid rgba(255,255,255,0.08)', backdropFilter: 'blur(12px)', boxShadow: '0 8px 32px rgba(0,0,0,0.4)' }}>
                    <div className="w-9 h-9 rounded-xl flex items-center justify-center mb-3" style={{ background: card.bg }}>
                      <card.icon className="w-4.5 h-4.5" style={{ color: card.color, width: 18, height: 18 }} />
                    </div>
                    <p className="text-xs mb-1" style={{ color: '#94a3b8' }}>{card.label}</p>
                    <p className="font-bold text-white text-sm">{card.value}</p>
                  </div>
                </motion.div>
              );
            })}

            {/* Dashed orbit rings */}
            <svg className="absolute inset-0 w-full h-full pointer-events-none">
              <ellipse cx="50%" cy="50%" rx="34%" ry="37%" fill="none" stroke="rgba(99,102,241,0.08)" strokeWidth="1" strokeDasharray="6 6" />
              <ellipse cx="50%" cy="50%" rx="22%" ry="24%" fill="none" stroke="rgba(139,92,246,0.1)" strokeWidth="1" strokeDasharray="4 4" />
            </svg>
          </div>
        </div>
      </div>

      {/* Bottom fade */}
      <div className="absolute bottom-0 inset-x-0 h-24 pointer-events-none" style={{ background: 'linear-gradient(to top, #0a0a0f, transparent)' }} />
    </section>
  );
}