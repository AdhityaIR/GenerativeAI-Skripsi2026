'use client';
import { motion } from 'framer-motion';
import { BarChart2, Brain, Languages, TrendingUp, AlertTriangle, ClipboardCheck, Lightbulb, Layers } from 'lucide-react';

const features = [
  { icon: BarChart2,      title: 'Validasi Taksonomi Bloom',         desc: 'LLM memvalidasi apakah level kognitif C1–C6 yang diklaim guru benar-benar sesuai dengan isi dan tuntutan soal.',       color: '#818cf8' },
  { icon: Brain,          title: 'Pemetaan Kompleksitas Kognitif',    desc: 'Menganalisis beban kognitif tiap soal berdasarkan teori Cognitive Load sesuai tahap perkembangan siswa.',      color: '#c084fc' },
  { icon: Languages,      title: 'Analisis Linguistik',               desc: 'Mengukur panjang kalimat, kosakata akademik, dan kompleksitas bahasa agar sesuai kemampuan baca siswa per jenjang.',      color: '#22d3ee' },
  { icon: TrendingUp,     title: 'Audit Kesulitan Butir Soal',        desc: 'LLM mengaudit tingkat kesulitan berdasarkan profil kemampuan nyata siswa, bukan hanya klaim subjektif guru.',             color: '#34d399' },
  { icon: AlertTriangle,  title: 'Deteksi Ambiguitas & Bias',         desc: 'Cross-verifikasi rule-based dan LLM untuk mendeteksi kalimat ambigu, tafsiran ganda, dan bias kognitif pada soal.',      color: '#fbbf24' },
  { icon: ClipboardCheck, title: 'Automated Item Review',             desc: 'Review otomatis kualitas soal berdasarkan 4 kriteria Standar Nasional Pendidikan sesuai Permendikbud No. 23/2016.',       color: '#f472b6' },
  { icon: Lightbulb,      title: 'Dashboard Chain-of-Thought',        desc: 'Setiap analisis LLM menggunakan prompting CoT 5–10 langkah eksplisit untuk memastikan akurasi dan konsistensi hasil.',   color: '#fb923c' },
  { icon: Layers,         title: 'Feedback Loop & Evaluasi Semantik', desc: 'LLM merekomendasikan iterasi soal berikutnya dengan evaluasi relevansi semantik via Sentence Transformers.',           color: '#2dd4bf' },
];

export function FeatureGrid() {
  return (
    <section style={{ background: '#0a0a0f' }} className="py-28 px-6">
      <div className="container mx-auto max-w-6xl">

        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }} transition={{ duration: 0.6 }}
          className="text-center mb-16"
        >
          <h2 className="font-black mb-5 leading-tight" style={{ fontSize: 'clamp(2.2rem, 4vw, 3.2rem)', color: '#f8fafc' }}>
            Apa yang Bisa{' '}
            <span style={{ background: 'linear-gradient(135deg, #818cf8, #c084fc)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              EduAssist
            </span>{' '}
            Lakukan?
          </h2>
          <p style={{ color: '#94a3b8' }} className="text-lg max-w-2xl mx-auto leading-relaxed font-normal">
            analisis berbasis AI dan riset pedagogis untuk membantu guru Indonesia membuat soal yang lebih baik dan terstandar.
          </p>
        </motion.div>

        {/* Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map((f, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.06, duration: 0.45 }}
              whileHover={{ y: -5 }}
              className="group relative rounded-2xl p-6 cursor-default transition-all duration-300"
              style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.08)' }}
              onMouseEnter={e => {
                (e.currentTarget as HTMLElement).style.background = 'rgba(255,255,255,0.07)';
                (e.currentTarget as HTMLElement).style.border = `1px solid ${f.color}40`;
              }}
              onMouseLeave={e => {
                (e.currentTarget as HTMLElement).style.background = 'rgba(255,255,255,0.04)';
                (e.currentTarget as HTMLElement).style.border = '1px solid rgba(255,255,255,0.08)';
              }}
            >
              <div className="w-11 h-11 rounded-xl flex items-center justify-center mb-5" style={{ background: f.color + '20' }}>
                <f.icon className="w-5 h-5" style={{ color: f.color }} />
              </div>
              <h3 className="font-bold mb-3 leading-snug" style={{ fontSize: '0.95rem', color: '#f1f5f9' }}>{f.title}</h3>
              <p className="leading-relaxed" style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{f.desc}</p>
            </motion.div>
          ))}
        </div>

        {/* CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }} transition={{ delay: 0.3 }}
          className="text-center mt-14"
        >
          <p style={{ color: '#64748b' }} className="text-base mb-5">Siap membuat soal yang lebih baik?</p>
          <a href="/upload"
            className="inline-flex items-center gap-2.5 px-8 py-4 rounded-xl font-bold text-white text-base transition-all"
            style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)', boxShadow: '0 0 30px rgba(99,102,241,0.35)' }}
          >
            Mulai Upload Materi →
          </a>
        </motion.div>
      </div>
    </section>
  );
}