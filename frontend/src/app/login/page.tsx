'use client';
import { useState, useEffect, useRef } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { Mail, Lock, ArrowRight, Eye, EyeOff, User } from 'lucide-react';
import { useAuthStore } from '@/store/useAuthStore';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// ── Three.js 3D Particle Background ──────────────────────────────────────────
function ThreeBackground() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (typeof window === 'undefined' || !canvasRef.current) return;
    const canvas = canvasRef.current;
    let animId: number;

    import('three').then((THREE) => {
      const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.setClearColor(0x020c1f, 1);
      renderer.setSize(window.innerWidth, window.innerHeight);

      const scene = new THREE.Scene();
      scene.fog = new THREE.FogExp2(0x020c1f, 0.009);
      const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
      camera.position.z = 90;

      // Particles
      const COUNT = 220;
      const pos = new Float32Array(COUNT * 3);
      const pts: { x: number; y: number; z: number }[] = [];
      for (let i = 0; i < COUNT; i++) {
        const x = (Math.random() - 0.5) * 200;
        const y = (Math.random() - 0.5) * 120;
        const z = (Math.random() - 0.5) * 90;
        pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
        pts.push({ x, y, z });
      }
      const pGeo = new THREE.BufferGeometry();
      pGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const pMesh = new THREE.Points(pGeo, new THREE.PointsMaterial({
        color: 0x3b82f6, size: 0.85, transparent: true, opacity: 0.8, sizeAttenuation: true,
      }));
      scene.add(pMesh);

      // Connection lines
      const lMat = new THREE.LineBasicMaterial({ color: 0x1d4ed8, transparent: true, opacity: 0.13 });
      for (let i = 0; i < COUNT; i++) {
        for (let j = i + 1; j < COUNT; j++) {
          const dx = pts[i].x - pts[j].x;
          const dy = pts[i].y - pts[j].y;
          const dz = pts[i].z - pts[j].z;
          if (Math.sqrt(dx * dx + dy * dy + dz * dz) < 28) {
            const lg = new THREE.BufferGeometry().setFromPoints([
              new THREE.Vector3(pts[i].x, pts[i].y, pts[i].z),
              new THREE.Vector3(pts[j].x, pts[j].y, pts[j].z),
            ]);
            scene.add(new THREE.Line(lg, lMat));
          }
        }
      }

      // Floating wireframe spheres — pakai any untuk hindari THREE namespace error
      const spheres: { m: any; vx: number; vy: number }[] = [];
      const sColors = [0x1d4ed8, 0x2563eb, 0x1e3a8a, 0x3b82f6, 0x0ea5e9, 0x60a5fa];
      sColors.forEach((c) => {
        const m = new THREE.Mesh(
          new THREE.SphereGeometry(Math.random() * 4 + 2, 10, 10),
          new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.07 + Math.random() * 0.08, wireframe: true })
        );
        m.position.set(
          (Math.random() - 0.5) * 150,
          (Math.random() - 0.5) * 100,
          (Math.random() - 0.5) * 50
        );
        scene.add(m);
        spheres.push({ m, vx: (Math.random() - 0.5) * 0.05, vy: (Math.random() - 0.5) * 0.04 });
      });

      // Mouse
      let mx = 0, my = 0;
      const onMouse = (e: MouseEvent) => {
        mx = (e.clientX / window.innerWidth - 0.5) * 2;
        my = -(e.clientY / window.innerHeight - 0.5) * 2;
      };
      window.addEventListener('mousemove', onMouse);

      // Resize
      const onResize = () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
      };
      window.addEventListener('resize', onResize);

      // Animate
      let t = 0;
      const animate = () => {
        animId = requestAnimationFrame(animate);
        t += 0.004;
        pMesh.rotation.y = t * 0.04 + mx * 0.06;
        pMesh.rotation.x = t * 0.015 + my * 0.04;
        camera.position.x += (mx * 10 - camera.position.x) * 0.018;
        camera.position.y += (my * 6 - camera.position.y) * 0.018;
        camera.lookAt(scene.position);
        spheres.forEach(({ m, vx, vy }) => {
          m.position.x += vx; m.position.y += vy;
          m.rotation.x += 0.003; m.rotation.y += 0.004;
          if (Math.abs(m.position.x) > 80) m.position.x *= -0.95;
          if (Math.abs(m.position.y) > 55) m.position.y *= -0.95;
        });
        renderer.render(scene, camera);
      };
      animate();

      (canvas as any)._cleanup = () => {
        cancelAnimationFrame(animId);
        window.removeEventListener('mousemove', onMouse);
        window.removeEventListener('resize', onResize);
        renderer.dispose();
      };
    }).catch(() => {});

    return () => {
      if ((canvas as any)._cleanup) (canvas as any)._cleanup();
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      style={{ position: 'fixed', inset: 0, zIndex: 0, width: '100vw', height: '100vh', display: 'block' }}
    />
  );
}

// ── Lottie Logo ───────────────────────────────────────────────────────────────
function LottieLogo({ size = 72 }: { size?: number }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!document.querySelector('#lottie-cdn')) {
      const s = document.createElement('script');
      s.id = 'lottie-cdn';
      s.src = 'https://unpkg.com/@lottiefiles/lottie-player@2.0.8/dist/lottie-player.js';
      document.head.appendChild(s);
    }
    const t = setTimeout(() => {
      if (!ref.current) return;
      ref.current.innerHTML = `<lottie-player
        src="https://assets9.lottiefiles.com/packages/lf20_DMgKk1.json"
        background="transparent" speed="1"
        style="width:${size}px;height:${size}px;"
        loop autoplay
      ></lottie-player>`;
    }, 600);
    return () => clearTimeout(t);
  }, [size]);
  return <div ref={ref} style={{ width: size, height: size, flexShrink: 0 }} />;
}

// ── Social Icons ──────────────────────────────────────────────────────────────
const IconGoogle = () => (
  <svg width="17" height="17" viewBox="0 0 24 24">
    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05"/>
    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
  </svg>
);

const IconGithub = () => (
  <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor">
    <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2z"/>
  </svg>
);

// ── Main Page ─────────────────────────────────────────────────────────────────
export default function LoginPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const redirectTo = searchParams.get('redirect') || '/upload';
  const { login } = useAuthStore();
  const [email, setEmail]         = useState('');
  const [password, setPassword]   = useState('');
  const [name, setName]           = useState('');
  const [showPw, setShowPw]       = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'login' | 'register'>('login');
  const [error, setError]         = useState('');

  const switchTab = (t: 'login' | 'register') => { setActiveTab(t); setError(''); };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    try {
      if (activeTab === 'register') {
        await axios.post(`${API_URL}/auth/register`, {
          email, password, name: name || email.split('@')[0],
        });
      }
      const fd = new URLSearchParams();
      fd.append('username', email);
      fd.append('password', password);
      const loginRes = await axios.post(`${API_URL}/auth/login`, fd, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      });
      const { access_token } = loginRes.data;
      const userRes = await axios.get(`${API_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${access_token}` },
      });
      login({
        id: String(userRes.data.id),
        email: userRes.data.email,
        name: userRes.data.name || userRes.data.email.split('@')[0],
      }, access_token);
      router.push(redirectTo);
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Terjadi kesalahan, coba lagi';
      setError(typeof msg === 'string' ? msg : 'Email atau password salah');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      <style>{`
        html, body {
          margin: 0 !important;
          padding: 0 !important;
          overflow: hidden !important;
          background: #020c1f !important;
          height: 100% !important;
        }
        .login-root {
          position: fixed;
          inset: 0;
          display: flex;
          overflow: hidden;
        }
        .vignette {
          position: fixed; inset: 0; z-index: 1; pointer-events: none;
          background:
            radial-gradient(ellipse 130% 130% at 50% 50%, transparent 10%, rgba(2,8,24,0.5) 100%),
            linear-gradient(to right, rgba(2,8,24,0.65) 0%, transparent 28%, transparent 72%, rgba(2,8,24,0.65) 100%),
            linear-gradient(to bottom, rgba(2,8,24,0.5) 0%, transparent 10%, transparent 90%, rgba(2,8,24,0.5) 100%);
        }
        .left-panel {
          position: relative; z-index: 2;
          width: 44%; height: 100vh;
          display: flex; flex-direction: column; justify-content: space-between;
          padding: 44px 52px;
          background: linear-gradient(145deg,
            rgba(6,14,44,0.88) 0%, rgba(10,22,60,0.84) 50%, rgba(5,10,34,0.9) 100%);
          backdrop-filter: blur(28px) saturate(160%);
          -webkit-backdrop-filter: blur(28px) saturate(160%);
          border-right: 1px solid rgba(96,165,250,0.1);
          overflow: hidden;
        }
        .right-panel {
          position: relative; z-index: 2;
          flex: 1; height: 100vh;
          display: flex; align-items: center; justify-content: center;
          padding: 24px 32px;
          background: rgba(2,8,24,0.42);
          backdrop-filter: blur(16px);
          -webkit-backdrop-filter: blur(16px);
          overflow-y: auto;
        }
        .form-card { width: 100%; max-width: 400px; padding: 8px 0; }
        .tab-wrap {
          display: flex; gap: 4px; padding: 4px; border-radius: 14px;
          background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.08);
          margin-bottom: 20px;
        }
        .tab-btn {
          flex: 1; padding: 10px 0; border-radius: 10px;
          font-size: 13px; font-weight: 600; border: none; cursor: pointer;
          transition: all 0.25s; background: transparent; color: rgba(148,180,255,0.4);
        }
        .tab-btn.active {
          background: linear-gradient(135deg, #1d4ed8, #1e3a8a);
          color: white; box-shadow: 0 2px 16px rgba(29,78,216,0.45);
        }
        .field { display: flex; flex-direction: column; gap: 7px; }
        .lbl {
          font-size: 11px; font-weight: 700; letter-spacing: 0.06em;
          text-transform: uppercase; color: rgba(186,210,255,0.58);
        }
        .lbl-row { display: flex; justify-content: space-between; align-items: center; }
        .inp-wrap { position: relative; }
        .inp {
          width: 100%; background: rgba(255,255,255,0.07);
          border: 1.5px solid rgba(96,165,250,0.18); border-radius: 13px;
          padding: 12px 16px 12px 42px; font-size: 14px;
          color: rgba(226,242,255,0.95); outline: none; transition: all 0.2s;
          box-sizing: border-box;
        }
        .inp::placeholder { color: rgba(148,180,255,0.28); }
        .inp:focus {
          background: rgba(255,255,255,0.1);
          border-color: rgba(96,165,250,0.55);
          box-shadow: 0 0 0 3px rgba(59,130,246,0.12);
        }
        .inp.pr { padding-right: 42px; }
        .inp-icon {
          position: absolute; left: 13px; top: 50%; transform: translateY(-50%);
          color: rgba(96,165,250,0.42); pointer-events: none;
          display: flex; align-items: center;
        }
        .inp-right {
          position: absolute; right: 13px; top: 50%; transform: translateY(-50%);
          background: none; border: none; cursor: pointer;
          color: rgba(148,180,255,0.42); display: flex; align-items: center; padding: 0;
        }
        .btn-submit {
          width: 100%; padding: 13px; border-radius: 13px; border: none;
          background: linear-gradient(135deg, #1d4ed8 0%, #1e3a8a 100%);
          color: white; font-size: 14px; font-weight: 700; letter-spacing: 0.02em;
          cursor: pointer; display: flex; align-items: center; justify-content: center;
          gap: 8px; transition: all 0.25s; margin-top: 4px;
          box-shadow: 0 4px 20px rgba(29,78,216,0.4), 0 1px 0 rgba(255,255,255,0.1) inset;
        }
        .btn-submit:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 8px 30px rgba(29,78,216,0.5), 0 1px 0 rgba(255,255,255,0.1) inset;
        }
        .btn-submit:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        .social-row { display: flex; gap: 10px; margin-bottom: 16px; }
        .social-btn {
          flex: 1; display: flex; align-items: center; justify-content: center;
          gap: 8px; padding: 10px 0; border-radius: 12px;
          border: 1.5px solid rgba(255,255,255,0.1);
          background: rgba(255,255,255,0.06); color: rgba(210,230,255,0.8);
          font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.2s;
        }
        .social-btn:hover {
          background: rgba(255,255,255,0.11); border-color: rgba(255,255,255,0.18);
          transform: translateY(-1px);
        }
        .divider {
          display: flex; align-items: center; gap: 10px;
          color: rgba(148,180,255,0.28); font-size: 11px; font-weight: 600;
          letter-spacing: 0.07em; text-transform: uppercase; margin-bottom: 16px;
        }
        .divider::before, .divider::after {
          content: ''; flex: 1; height: 1px; background: rgba(96,165,250,0.1);
        }
        .error-box {
          background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.25);
          border-radius: 12px; padding: 10px 14px; font-size: 13px;
          color: #fca5a5; margin-bottom: 14px;
          display: flex; align-items: center; gap: 8px;
        }
        .feat-dot {
          width: 20px; height: 20px; border-radius: 50%; flex-shrink: 0;
          display: flex; align-items: center; justify-content: center;
          background: rgba(59,130,246,0.15); border: 1px solid rgba(96,165,250,0.3);
        }
        .spinner {
          width: 17px; height: 17px;
          border: 2px solid rgba(255,255,255,0.25); border-top-color: white;
          border-radius: 50%; animation: spin 0.7s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        @media (max-width: 1023px) {
          .left-panel { display: none; }
          .right-panel { background: rgba(2,8,24,0.6); }
        }
      `}</style>

      <ThreeBackground />
      <div className="vignette" />

      <div className="login-root">

        {/* Left Panel */}
        <div className="left-panel">
          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            <LottieLogo size={72} />
            <span style={{ fontSize: 22, fontWeight: 900, color: 'white', letterSpacing: '-0.02em' }}>
              EduAssist
            </span>
          </div>

          <div>
            <h2 style={{
              fontSize: 34, fontWeight: 900, color: 'white',
              lineHeight: 1.2, marginBottom: 14, letterSpacing: '-0.03em',
            }}>
              Platform Analisis Soal<br />untuk Guru Indonesia
            </h2>
            <p style={{ color: 'rgba(147,197,253,0.7)', fontSize: 14, lineHeight: 1.75, marginBottom: 34 }}>
              Generate soal LOTS & HOTS berkualitas dengan analisis berbasis AI sesuai Kurikulum Nasional.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {[
                'Validasi Taksonomi Bloom C1–C6',
                'Deteksi ambiguitas & bias kognitif',
                'Item Review berbasis SNP',
                'Feedback loop otomatis',
              ].map((f, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div className="feat-dot">
                    <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#60a5fa' }} />
                  </div>
                  <span style={{ fontSize: 13, color: 'rgba(186,210,255,0.82)' }}>{f}</span>
                </div>
              ))}
            </div>
          </div>

          <p style={{ fontSize: 12, color: 'rgba(96,165,250,0.38)' }}>© 2025 EduAssist</p>
        </div>

        {/* Right Panel */}
        <div className="right-panel">
          <motion.div
            className="form-card"
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
          >
            <h1 style={{
              fontSize: 26, fontWeight: 900, color: 'rgba(226,242,255,0.97)',
              marginBottom: 6, letterSpacing: '-0.025em', lineHeight: 1.2,
            }}>
              {activeTab === 'login' ? 'Selamat datang' : 'Buat akun baru'}
            </h1>
            <p style={{ color: 'rgba(148,180,255,0.5)', fontSize: 13, marginBottom: 22, lineHeight: 1.6 }}>
              {activeTab === 'login'
                ? 'Masuk ke akun Anda untuk melanjutkan'
                : 'Daftar gratis dan mulai membuat soal'}
            </p>

            {/* Tabs */}
            <div className="tab-wrap">
              <button
                className={`tab-btn${activeTab === 'login' ? ' active' : ''}`}
                onClick={() => switchTab('login')}
              >
                Masuk
              </button>
              <button
                className={`tab-btn${activeTab === 'register' ? ' active' : ''}`}
                onClick={() => switchTab('register')}
              >
                Daftar
              </button>
            </div>

            {/* Social */}
            <div className="social-row">
              <button className="social-btn" type="button"><IconGoogle /> Google</button>
              <button className="social-btn" type="button"><IconGithub /> GitHub</button>
            </div>

            <div className="divider">atau dengan email</div>

            {error && <div className="error-box">⚠ {error}</div>}

            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 13 }}>

              <AnimatePresence mode="wait">
                {activeTab === 'register' && (
                  <motion.div
                    key="name-field"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    transition={{ duration: 0.2 }}
                    style={{ overflow: 'hidden' }}
                  >
                    <div className="field">
                      <label className="lbl">Nama Lengkap</label>
                      <div className="inp-wrap">
                        <span className="inp-icon"><User size={15} /></span>
                        <input
                          className="inp"
                          type="text"
                          placeholder="Nama lengkap Anda"
                          value={name}
                          onChange={e => setName(e.target.value)}
                        />
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              <div className="field">
                <label className="lbl">Email</label>
                <div className="inp-wrap">
                  <span className="inp-icon"><Mail size={15} /></span>
                  <input
                    className="inp"
                    type="email"
                    placeholder="nama@email.com"
                    value={email}
                    onChange={e => setEmail(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div className="field">
                <div className="lbl-row">
                  <label className="lbl" style={{ margin: 0 }}>Password</label>
                  {activeTab === 'login' && (
                    <button
                      type="button"
                      style={{
                        fontSize: 12, fontWeight: 600, color: '#60a5fa',
                        background: 'none', border: 'none', cursor: 'pointer', padding: 0,
                      }}
                    >
                      Lupa password?
                    </button>
                  )}
                </div>
                <div className="inp-wrap">
                  <span className="inp-icon"><Lock size={15} /></span>
                  <input
                    className="inp pr"
                    type={showPw ? 'text' : 'password'}
                    placeholder="••••••••"
                    value={password}
                    onChange={e => setPassword(e.target.value)}
                    required
                  />
                  <button type="button" className="inp-right" onClick={() => setShowPw(!showPw)}>
                    {showPw ? <EyeOff size={14} /> : <Eye size={14} />}
                  </button>
                </div>
              </div>

              <button type="submit" className="btn-submit" disabled={isLoading}>
                {isLoading
                  ? <><div className="spinner" /> Memproses...</>
                  : <>{activeTab === 'login' ? 'Masuk' : 'Buat Akun'} <ArrowRight size={15} /></>
                }
              </button>
            </form>

            <p style={{ textAlign: 'center', fontSize: 13, color: 'rgba(148,180,255,0.45)', marginTop: 16 }}>
              {activeTab === 'login' ? 'Belum punya akun?' : 'Sudah punya akun?'}{' '}
              <button
                type="button"
                onClick={() => switchTab(activeTab === 'login' ? 'register' : 'login')}
                style={{ color: '#60a5fa', fontWeight: 700, background: 'none', border: 'none', cursor: 'pointer' }}
              >
                {activeTab === 'login' ? 'Daftar sekarang' : 'Masuk'}
              </button>
            </p>

            {activeTab === 'register' && (
              <p style={{ textAlign: 'center', fontSize: 11, color: 'rgba(148,180,255,0.28)', marginTop: 8 }}>
                Dengan mendaftar, kamu menyetujui{' '}
                <span style={{ color: '#60a5fa', cursor: 'pointer' }}>Syarat & Ketentuan</span> kami.
              </p>
            )}
          </motion.div>
        </div>
      </div>
    </>
  );
}