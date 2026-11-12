'use client';
import { GitCompare, Database, CheckCircle, AlertTriangle, Info } from 'lucide-react';

interface SemanticAnalysisCardProps {
  stats: any;
}

export function SemanticAnalysisCard({ stats }: SemanticAnalysisCardProps) {
  const semantic = stats?.semanticData || stats?.apiData?.dimensions?.semantic;


  // Belum ada data analisis
  if (!semantic) {
    return (
      <div className="text-center py-12">
        <GitCompare className="w-12 h-12 text-gray-300 mx-auto mb-4" />
        <p className="text-gray-500 font-medium">Analisis Semantik Belum Dijalankan</p>
        <p className="text-gray-400 text-sm mt-2">
          Klik tombol "Analisis dengan LLM" di atas untuk menjalankan analisis semantik
        </p>
      </div>
    );
  }

  const {
    total,
    avg_relevance_score,
    relevance_distribution,
    duplicate_analysis,
    history_duplicate_analysis,
    vector_db_stats,
    overall_status,
    recommendation,
    results,
  } = semantic;

  const relevancePct = Math.round((avg_relevance_score || 0) * 100);
  const duplicates = duplicate_analysis?.duplicates_found || [];
  const historyDuplicates = history_duplicate_analysis?.duplicates_with_history || [];

  // Warna skor relevansi
  const relevanceColor =
    relevancePct >= 60 ? '#22c55e' :
    relevancePct >= 40 ? '#f59e0b' : '#ef4444';

  return (
    <div>
      <h3 className="text-xl font-semibold text-dark mb-6 flex items-center gap-2">
        <GitCompare className="w-5 h-5 text-primary" />
        Analisis Semantik & Kemiripan Soal
      </h3>

      {/* ── Overview Cards ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {/* Skor Relevansi */}
        <div className="rounded-2xl p-5 text-center" style={{ background: '#f8fafc', border: '1.5px solid #e2e8f0' }}>
          <p className="text-xs text-gray-400 mb-1">Rata-rata Relevansi</p>
          <p className="text-3xl font-black" style={{ color: relevanceColor }}>{relevancePct}%</p>
          <p className="text-xs text-gray-500 mt-1">vs materi</p>
        </div>

        {/* Total Soal */}
        <div className="rounded-2xl p-5 text-center" style={{ background: '#f8fafc', border: '1.5px solid #e2e8f0' }}>
          <p className="text-xs text-gray-400 mb-1">Total Soal</p>
          <p className="text-3xl font-black text-gray-800">{total}</p>
          <p className="text-xs text-gray-500 mt-1">dianalisis</p>
        </div>

        {/* Duplikat dalam Sesi */}
        <div className="rounded-2xl p-5 text-center" style={{
          background: duplicates.length > 0 ? '#fef2f2' : '#f0fdf4',
          border: `1.5px solid ${duplicates.length > 0 ? '#fecaca' : '#bbf7d0'}`
        }}>
          <p className="text-xs text-gray-400 mb-1">Duplikat Sesi Ini</p>
          <p className="text-3xl font-black" style={{ color: duplicates.length > 0 ? '#ef4444' : '#22c55e' }}>
            {duplicates.length}
          </p>
          <p className="text-xs text-gray-500 mt-1">pasang soal mirip</p>
        </div>

        {/* Duplikat History */}
        <div className="rounded-2xl p-5 text-center" style={{
          background: historyDuplicates.length > 0 ? '#fff7ed' : '#f0fdf4',
          border: `1.5px solid ${historyDuplicates.length > 0 ? '#fed7aa' : '#bbf7d0'}`
        }}>
          <p className="text-xs text-gray-400 mb-1">Duplikat History</p>
          <p className="text-3xl font-black" style={{ color: historyDuplicates.length > 0 ? '#f59e0b' : '#22c55e' }}>
            {historyDuplicates.length}
          </p>
          <p className="text-xs text-gray-500 mt-1">mirip soal lama</p>
        </div>
      </div>

      {/* ── Status Bar ── */}
      <div className="rounded-xl p-4 mb-6 flex items-center gap-3" style={{
        background: relevancePct >= 50 && duplicates.length === 0 ? '#f0fdf4' : '#fef2f2',
        border: `1px solid ${relevancePct >= 50 && duplicates.length === 0 ? '#bbf7d0' : '#fecaca'}`
      }}>
        {relevancePct >= 50 && duplicates.length === 0
          ? <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
          : <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0" />
        }
        <p className="text-sm font-medium text-gray-700">{overall_status}</p>
      </div>

      {/* ── Distribusi Relevansi ── */}
      {relevance_distribution && (
        <div className="mb-6">
          <p className="text-sm font-semibold text-gray-700 mb-3">Distribusi Relevansi Soal vs Materi</p>
          <div className="flex gap-3">
            {Object.entries(relevance_distribution).map(([level, count]: [string, any]) => {
              const color = level === 'Tinggi' ? '#22c55e' : level === 'Sedang' ? '#f59e0b' : '#ef4444';
              const bg = level === 'Tinggi' ? '#f0fdf4' : level === 'Sedang' ? '#fff7ed' : '#fef2f2';
              const border = level === 'Tinggi' ? '#bbf7d0' : level === 'Sedang' ? '#fed7aa' : '#fecaca';
              return (
                <div key={level} className="flex-1 rounded-xl p-4 text-center"
                  style={{ background: bg, border: `1.5px solid ${border}` }}>
                  <p className="text-2xl font-black" style={{ color }}>{count}</p>
                  <p className="text-xs text-gray-500 mt-1">Relevansi {level}</p>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ── Duplikat dalam sesi ── */}
      {duplicates.length > 0 && (
        <div className="mb-6">
          <p className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-red-400" />
            Soal yang Terdeteksi Mirip (Dalam Sesi Ini)
          </p>
          <div className="space-y-2">
            {duplicates.map((d: any, i: number) => (
              <div key={i} className="rounded-xl p-4 flex items-center justify-between"
                style={{ background: '#fef2f2', border: '1px solid #fecaca' }}>
                <p className="text-sm text-gray-700">
                  Soal <span className="font-bold text-red-500">{d.question_1}</span> &amp;
                  Soal <span className="font-bold text-red-500">{d.question_2}</span>
                  <span className="ml-2 text-xs px-2 py-0.5 rounded-full font-semibold"
                    style={{ background: '#fee2e2', color: '#dc2626' }}>
                    {d.level}
                  </span>
                </p>
                <p className="text-sm font-black" style={{ color: '#ef4444' }}>
                  {Math.round(d.similarity_score * 100)}% mirip
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Duplikat dengan history ── */}
      {historyDuplicates.length > 0 && (
        <div className="mb-6">
          <p className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-orange-400" />
            Soal Mirip dengan History Sebelumnya
          </p>
          <div className="space-y-2">
            {historyDuplicates.slice(0, 5).map((d: any, i: number) => (
              <div key={i} className="rounded-xl p-4"
                style={{ background: '#fff7ed', border: '1px solid #fed7aa' }}>
                <div className="flex items-center justify-between mb-1">
                  <p className="text-sm font-semibold text-gray-700">
                    Soal {d.new_question_number} — {d.similarity_score}% mirip soal lama
                  </p>
                  <span className="text-xs px-2 py-0.5 rounded-full font-medium"
                    style={{ background: '#fef3c7', color: '#d97706' }}>
                    {d.history_subject} {d.history_level?.toUpperCase()} Kelas {d.history_grade}
                  </span>
                </div>
                <p className="text-xs text-gray-500 italic">"{d.similar_from_history}..."</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Per soal relevansi ── */}
      {results && results.length > 0 && (
        <div className="mb-6">
          <p className="text-sm font-semibold text-gray-700 mb-3">Skor Relevansi Per Soal</p>
          <div className="space-y-2">
            {results.map((r: any) => {
              const pct = Math.round(r.relevance_score * 100);
              const barColor = pct >= 60 ? '#22c55e' : pct >= 40 ? '#f59e0b' : '#ef4444';
              return (
                <div key={r.question_number} className="flex items-center gap-3">
                  <span className="text-xs font-bold text-gray-500 w-12 flex-shrink-0">
                    Soal {r.question_number}
                  </span>
                  <div className="flex-1 h-2 rounded-full overflow-hidden" style={{ background: '#e2e8f0' }}>
                    <div className="h-full rounded-full transition-all"
                      style={{ width: `${pct}%`, background: barColor }} />
                  </div>
                  <span className="text-xs font-bold w-10 text-right flex-shrink-0"
                    style={{ color: barColor }}>{pct}%</span>
                  <span className="text-xs text-gray-400 w-16 flex-shrink-0">{r.relevance_level}</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ── Vector DB Stats ── */}
      {vector_db_stats && (
        <div className="rounded-xl p-4 flex items-center gap-3"
          style={{ background: '#f8fafc', border: '1px solid #e2e8f0' }}>
          <Database className="w-5 h-5 text-indigo-400 flex-shrink-0" />
          <div>
            <p className="text-sm font-semibold text-gray-700">ChromaDB Vector Database</p>
            <p className="text-xs text-gray-400 mt-0.5">
              {vector_db_stats.total_questions} soal tersimpan · {vector_db_stats.status}
            </p>
          </div>
        </div>
      )}

      {/* Rekomendasi */}
      <div className="mt-4 rounded-xl p-4 flex items-start gap-3"
        style={{ background: '#eef2ff', border: '1px solid #c7d2fe' }}>
        <Info className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" />
        <p className="text-sm text-indigo-700">{recommendation}</p>
      </div>
    </div>
  );
}