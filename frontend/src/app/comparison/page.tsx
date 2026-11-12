'use client';
// frontend/src/app/comparison/page.tsx
import { useState } from 'react';
import api from '@/lib/api';

interface ModelOutput {
  model: string;
  output: string | null;
  error: string | null;
}

interface Metrics {
  bleu4_api: number;
  bleu4_local: number;
  rouge_l_api: number;
  rouge_l_local: number;
  similarity_api_vs_local: number;
  winner_bleu4: string;
  winner_rouge_l: string;
}

interface CompareResult {
  api: ModelOutput;
  local: ModelOutput;
  metrics: Metrics | null;
  total_time_seconds: number;
  message: string;
}

const SAMPLE_PROMPTS = [
  'Jelaskan proses fotosintesis pada tumbuhan hijau!',
  'Analisis dampak revolusi industri terhadap kehidupan masyarakat!',
  'Evaluasi kebijakan pemerintah dalam mengatasi kemiskinan di Indonesia!',
  'Bandingkan sistem pemerintahan demokrasi dan monarki!',
];

export default function ComparisonPage() {
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<CompareResult | null>(null);
  const [error, setError] = useState('');
  const [history, setHistory] = useState<CompareResult[]>([]);

  const handleCompare = async () => {
    if (!prompt.trim()) { setError('Masukkan prompt soal terlebih dahulu'); return; }
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await api.post('/comparison/generate', { prompt });
      setResult(res.data);
      setHistory(prev => [res.data, ...prev].slice(0, 10));
    } catch (e: any) {
      setError(e.response?.data?.detail || 'Gagal melakukan perbandingan');
    } finally {
      setLoading(false);
    }
  };

  const getWinnerColor = (winner: string, side: string) => {
    if (winner === 'tie') return '#fbbf24';
    return winner === side ? '#34d399' : '#ef4444';
  };

  const getWinnerLabel = (winner: string, side: string) => {
    if (winner === 'tie') return '🟡 Seri';
    return winner === side ? '🏆 Menang' : '❌ Kalah';
  };

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #f8fafc, #eff6ff)', paddingTop: 100, paddingBottom: 60 }}>
      <div style={{ maxWidth: 1100, margin: '0 auto', padding: '0 24px' }}>

        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: 36 }}>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, background: '#ede9fe', color: '#6d28d9', padding: '4px 14px', borderRadius: 20, fontSize: 12, fontWeight: 700, marginBottom: 12 }}>
            ⚖️ Perbandingan Model LLM
          </div>
          <h1 style={{ fontSize: 32, fontWeight: 900, color: '#1e1b4b', marginBottom: 8 }}>
            Qwen API vs Qwen Lokal
          </h1>
          <p style={{ fontSize: 14, color: '#64748b', maxWidth: 600, margin: '0 auto' }}>
            Bandingkan output soal dari Qwen3-max (API Komersil) vs Qwen3-1.7B (Lokal HuggingFace) menggunakan metrik BLEU-4 & ROUGE-L
          </p>
        </div>

        {/* Input */}
        <div style={{ background: '#fff', borderRadius: 16, padding: 24, marginBottom: 20, boxShadow: '0 4px 20px rgba(0,0,0,0.06)', border: '1px solid #e2e8f0' }}>
          <label style={{ fontSize: 13, fontWeight: 700, color: '#374151', display: 'block', marginBottom: 8 }}>
            Prompt / Instruksi Soal
          </label>
          <textarea
            value={prompt}
            onChange={e => setPrompt(e.target.value)}
            placeholder="Contoh: Jelaskan proses fotosintesis pada tumbuhan hijau!"
            rows={3}
            style={{ width: '100%', padding: '12px 14px', borderRadius: 10, border: '1.5px solid #e2e8f0', fontSize: 14, color: '#374151', outline: 'none', resize: 'vertical', fontFamily: 'inherit', boxSizing: 'border-box' }}
          />

          {/* Sample prompts */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 10, marginBottom: 14 }}>
            <span style={{ fontSize: 11, color: '#94a3b8', alignSelf: 'center' }}>Contoh:</span>
            {SAMPLE_PROMPTS.map((p, i) => (
              <button key={i} onClick={() => setPrompt(p)} style={{ fontSize: 11, padding: '3px 10px', borderRadius: 6, border: '1px solid #e2e8f0', background: '#f8fafc', color: '#6366f1', cursor: 'pointer', transition: 'all 0.15s' }}>
                {p.slice(0, 40)}...
              </button>
            ))}
          </div>

          {error && (
            <div style={{ background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 8, padding: '8px 12px', fontSize: 13, color: '#dc2626', marginBottom: 12 }}>
              ⚠️ {error}
            </div>
          )}

          <button
            onClick={handleCompare}
            disabled={loading || !prompt.trim()}
            style={{
              width: '100%', padding: '12px', borderRadius: 10, border: 'none',
              background: loading ? '#94a3b8' : 'linear-gradient(135deg, #6366f1, #8b5cf6)',
              color: '#fff', fontSize: 14, fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
              boxShadow: loading ? 'none' : '0 4px 14px rgba(99,102,241,0.35)',
              transition: 'all 0.2s',
            }}
          >
            {loading ? (
              <>
                <svg style={{ animation: 'spin 0.7s linear infinite' }} width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                Membandingkan kedua model...
                <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
              </>
            ) : (
              <>⚖️ Bandingkan Sekarang</>
            )}
          </button>
        </div>

        {/* Result */}
        {result && (
          <div style={{ marginBottom: 24 }}>

            {/* Output kedua model */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
              {/* API */}
              <div style={{ background: '#fff', borderRadius: 14, padding: 20, border: '1.5px solid #e0e7ff', boxShadow: '0 2px 12px rgba(99,102,241,0.08)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                  <span style={{ fontSize: 18 }}>☁️</span>
                  <div>
                    <div style={{ fontSize: 13, fontWeight: 800, color: '#4f46e5' }}>{result.api.model}</div>
                    <div style={{ fontSize: 11, color: '#94a3b8' }}>API Komersil · Online</div>
                  </div>
                </div>
                {result.api.output ? (
                  <div style={{ background: '#f5f3ff', borderRadius: 8, padding: '12px 14px', fontSize: 14, color: '#1e1b4b', lineHeight: 1.6, fontStyle: 'italic' }}>
                    "{result.api.output}"
                  </div>
                ) : (
                  <div style={{ background: '#fef2f2', borderRadius: 8, padding: '12px 14px', fontSize: 13, color: '#dc2626' }}>
                    ❌ {result.api.error || 'Gagal generate'}
                  </div>
                )}
              </div>

              {/* Local */}
              <div style={{ background: '#fff', borderRadius: 14, padding: 20, border: '1.5px solid #d1fae5', boxShadow: '0 2px 12px rgba(52,211,153,0.08)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                  <span style={{ fontSize: 18 }}>💻</span>
                  <div>
                    <div style={{ fontSize: 13, fontWeight: 800, color: '#059669' }}>{result.local.model}</div>
                    <div style={{ fontSize: 11, color: '#94a3b8' }}>HuggingFace · Offline</div>
                  </div>
                </div>
                {result.local.output ? (
                  <div style={{ background: '#f0fdf4', borderRadius: 8, padding: '12px 14px', fontSize: 14, color: '#14532d', lineHeight: 1.6, fontStyle: 'italic' }}>
                    "{result.local.output}"
                  </div>
                ) : (
                  <div style={{ background: '#fef2f2', borderRadius: 8, padding: '12px 14px', fontSize: 13, color: '#dc2626' }}>
                    ❌ {result.local.error || 'Gagal generate'}
                  </div>
                )}
              </div>
            </div>

            {/* Metrik perbandingan */}
            {result.metrics && (
              <div style={{ background: '#fff', borderRadius: 14, padding: 20, border: '1px solid #e2e8f0', boxShadow: '0 2px 12px rgba(0,0,0,0.04)' }}>
                <h3 style={{ fontSize: 14, fontWeight: 800, color: '#1e293b', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
                  📊 Metrik Perbandingan
                  <span style={{ fontSize: 11, fontWeight: 400, color: '#94a3b8' }}>
                    BLEU-4 (Papineni et al., 2002) · ROUGE-L (Lin, 2004)
                  </span>
                </h3>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12, marginBottom: 16 }}>
                  {/* BLEU-4 */}
                  <div style={{ background: '#f8fafc', borderRadius: 10, padding: 14, border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: 11, color: '#94a3b8', fontWeight: 600, marginBottom: 10 }}>BLEU-4 Score</div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                      <span style={{ fontSize: 12, color: '#4f46e5' }}>☁️ API</span>
                      <span style={{ fontSize: 14, fontWeight: 800, color: getWinnerColor(result.metrics.winner_bleu4, 'api') }}>
                        {(result.metrics.bleu4_api * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                      <span style={{ fontSize: 12, color: '#059669' }}>💻 Lokal</span>
                      <span style={{ fontSize: 14, fontWeight: 800, color: getWinnerColor(result.metrics.winner_bleu4, 'local') }}>
                        {(result.metrics.bleu4_local * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div style={{ fontSize: 11, fontWeight: 700, color: getWinnerColor(result.metrics.winner_bleu4, result.metrics.winner_bleu4), textAlign: 'center', padding: '4px', background: '#f1f5f9', borderRadius: 6 }}>
                      {result.metrics.winner_bleu4 === 'tie' ? '🟡 Seri' : result.metrics.winner_bleu4 === 'api' ? '🏆 API Menang' : '🏆 Lokal Menang'}
                    </div>
                  </div>

                  {/* ROUGE-L */}
                  <div style={{ background: '#f8fafc', borderRadius: 10, padding: 14, border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: 11, color: '#94a3b8', fontWeight: 600, marginBottom: 10 }}>ROUGE-L Score</div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                      <span style={{ fontSize: 12, color: '#4f46e5' }}>☁️ API</span>
                      <span style={{ fontSize: 14, fontWeight: 800, color: getWinnerColor(result.metrics.winner_rouge_l, 'api') }}>
                        {(result.metrics.rouge_l_api * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                      <span style={{ fontSize: 12, color: '#059669' }}>💻 Lokal</span>
                      <span style={{ fontSize: 14, fontWeight: 800, color: getWinnerColor(result.metrics.winner_rouge_l, 'local') }}>
                        {(result.metrics.rouge_l_local * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div style={{ fontSize: 11, fontWeight: 700, color: '#374151', textAlign: 'center', padding: '4px', background: '#f1f5f9', borderRadius: 6 }}>
                      {result.metrics.winner_rouge_l === 'tie' ? '🟡 Seri' : result.metrics.winner_rouge_l === 'api' ? '🏆 API Menang' : '🏆 Lokal Menang'}
                    </div>
                  </div>

                  {/* Similarity */}
                  <div style={{ background: '#f8fafc', borderRadius: 10, padding: 14, border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: 11, color: '#94a3b8', fontWeight: 600, marginBottom: 10 }}>Kemiripan Output</div>
                    <div style={{ textAlign: 'center', marginBottom: 8 }}>
                      <div style={{ fontSize: 28, fontWeight: 900, color: '#6366f1' }}>
                        {(result.metrics.similarity_api_vs_local * 100).toFixed(1)}%
                      </div>
                      <div style={{ fontSize: 11, color: '#94a3b8' }}>API vs Lokal</div>
                    </div>
                    <div style={{ fontSize: 11, color: '#374151', textAlign: 'center', padding: '4px', background: '#f1f5f9', borderRadius: 6 }}>
                      {result.metrics.similarity_api_vs_local >= 0.7 ? '🟢 Sangat mirip' : result.metrics.similarity_api_vs_local >= 0.4 ? '🟡 Cukup mirip' : '🔴 Berbeda jauh'}
                    </div>
                  </div>
                </div>

                <div style={{ fontSize: 11, color: '#94a3b8', textAlign: 'center', borderTop: '1px solid #f1f5f9', paddingTop: 10 }}>
                  Waktu total: {result.total_time_seconds}s · Metrik dihitung terhadap prompt sebagai referensi
                </div>
              </div>
            )}
          </div>
        )}

        {/* History */}
        {history.length > 1 && (
          <div style={{ background: '#fff', borderRadius: 14, padding: 20, border: '1px solid #e2e8f0' }}>
            <h3 style={{ fontSize: 14, fontWeight: 700, color: '#1e293b', marginBottom: 12 }}>🕐 Riwayat Perbandingan</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {history.slice(1).map((h, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '10px 12px', background: '#f8fafc', borderRadius: 8, border: '1px solid #e2e8f0' }}>
                  <span style={{ fontSize: 11, color: '#94a3b8', width: 20 }}>#{i + 2}</span>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: 12, color: '#374151', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      API: {h.api.output?.slice(0, 60) || '❌ Gagal'}...
                    </div>
                    <div style={{ fontSize: 12, color: '#64748b', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', marginTop: 2 }}>
                      Lokal: {h.local.output?.slice(0, 60) || '❌ Gagal'}...
                    </div>
                  </div>
                  {h.metrics && (
                    <div style={{ fontSize: 11, color: '#6366f1', fontWeight: 700, flexShrink: 0 }}>
                      BLEU: {(h.metrics.bleu4_api * 100).toFixed(0)}% vs {(h.metrics.bleu4_local * 100).toFixed(0)}%
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}