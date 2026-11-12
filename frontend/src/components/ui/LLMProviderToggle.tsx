'use client';
// frontend/src/components/ui/LLMProviderToggle.tsx
import { useState, useEffect } from 'react';
import api from '@/lib/api';

interface LLMStatus {
  current_provider: string;
  api: { model: string; type: string };
  local: { model_id: string; loaded: boolean; device: string; type: string };
}

export function LLMProviderToggle() {
  const [status, setStatus] = useState<LLMStatus | null>(null);
  const [switching, setSwitching] = useState(false);
  const [open, setOpen] = useState(false);

  const fetchStatus = async () => {
    try {
      const res = await api.get('/settings/llm');
      setStatus(res.data);
    } catch {}
  };

  useEffect(() => { fetchStatus(); }, []);

  const handleSwitch = async (provider: 'api' | 'local') => {
    if (switching || status?.current_provider === provider) return;
    setSwitching(true);
    try {
      const res = await api.post('/settings/llm/switch', { provider });
      setStatus(res.data);
    } catch (e) {
      alert('Gagal switch provider. Pastikan backend berjalan.');
    } finally {
      setSwitching(false);
      setOpen(false);
    }
  };

  if (!status) return null;

  const isAPI = status.current_provider === 'api';

  return (
    <div style={{ position: 'relative' }}>
      <button
        onClick={() => setOpen(!open)}
        style={{
          display: 'flex', alignItems: 'center', gap: 6,
          padding: '5px 10px', borderRadius: 8, border: '1px solid',
          borderColor: isAPI ? 'rgba(99,102,241,0.3)' : 'rgba(52,211,153,0.3)',
          background: isAPI ? 'rgba(99,102,241,0.08)' : 'rgba(52,211,153,0.08)',
          cursor: 'pointer', fontSize: 12, fontWeight: 600,
          color: isAPI ? '#6366f1' : '#34d399',
          transition: 'all 0.2s',
        }}
      >
        <span style={{ width: 6, height: 6, borderRadius: '50%', background: isAPI ? '#6366f1' : '#34d399', flexShrink: 0 }} />
        {isAPI ? 'Qwen API' : 'Qwen Lokal'}
        <svg width="12" height="12" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {open && (
        <>
          <div style={{ position: 'fixed', inset: 0, zIndex: 40 }} onClick={() => setOpen(false)} />
          <div style={{
            position: 'absolute', top: '100%', right: 0, marginTop: 6,
            background: '#1e1b4b', border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: 12, padding: 12, minWidth: 240, zIndex: 50,
            boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
          }}>
            <p style={{ fontSize: 11, color: 'rgba(255,255,255,0.4)', marginBottom: 10, fontWeight: 600, letterSpacing: '0.06em', textTransform: 'uppercase' }}>
              Pilih Model LLM
            </p>

            {/* API Option */}
            <button
              onClick={() => handleSwitch('api')}
              disabled={switching}
              style={{
                width: '100%', padding: '10px 12px', borderRadius: 8,
                border: `1px solid ${isAPI ? 'rgba(99,102,241,0.5)' : 'rgba(255,255,255,0.08)'}`,
                background: isAPI ? 'rgba(99,102,241,0.15)' : 'transparent',
                cursor: switching ? 'not-allowed' : 'pointer',
                textAlign: 'left', marginBottom: 6, transition: 'all 0.2s',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: '#fff' }}>☁️ Qwen API</div>
                  <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.45)', marginTop: 2 }}>qwen3-max · Komersil · Online</div>
                </div>
                {isAPI && <span style={{ fontSize: 10, background: '#6366f1', color: '#fff', padding: '2px 7px', borderRadius: 4, fontWeight: 700 }}>AKTIF</span>}
              </div>
            </button>

            {/* Local Option */}
            <button
              onClick={() => handleSwitch('local')}
              disabled={switching}
              style={{
                width: '100%', padding: '10px 12px', borderRadius: 8,
                border: `1px solid ${!isAPI ? 'rgba(52,211,153,0.5)' : 'rgba(255,255,255,0.08)'}`,
                background: !isAPI ? 'rgba(52,211,153,0.1)' : 'transparent',
                cursor: switching ? 'not-allowed' : 'pointer',
                textAlign: 'left', marginBottom: 10, transition: 'all 0.2s',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: '#fff' }}>💻 Qwen Lokal</div>
                  <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.45)', marginTop: 2 }}>
                    {status.local.model_id} · HuggingFace · Offline
                  </div>
                  <div style={{ fontSize: 10, color: status.local.loaded ? '#34d399' : '#fbbf24', marginTop: 2 }}>
                    {status.local.loaded ? `✅ Loaded (${status.local.device})` : '⏳ Belum di-load (load saat pertama pakai)'}
                  </div>
                </div>
                {!isAPI && <span style={{ fontSize: 10, background: '#34d399', color: '#000', padding: '2px 7px', borderRadius: 4, fontWeight: 700 }}>AKTIF</span>}
              </div>
            </button>

            <div style={{ borderTop: '1px solid rgba(255,255,255,0.07)', paddingTop: 8 }}>
              <p style={{ fontSize: 10, color: 'rgba(255,255,255,0.3)', lineHeight: 1.5 }}>
                💡 Switch tidak perlu restart server. Model lokal akan di-download otomatis saat pertama kali dipakai (~3-4GB).
              </p>
            </div>

            {switching && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: 8, fontSize: 12, color: '#fbbf24' }}>
                <svg style={{ animation: 'spin 0.7s linear infinite' }} width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                Switching provider...
                <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}