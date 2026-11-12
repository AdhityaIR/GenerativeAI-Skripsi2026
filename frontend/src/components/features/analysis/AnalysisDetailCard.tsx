'use client';
import { Card } from '@/components/ui/Card';
import { Layers } from 'lucide-react';

interface AnalysisDetailCardProps {
  type: string;
  stats: any;
}

export function AnalysisDetailCard({ type, stats }: AnalysisDetailCardProps) {
  const total = stats.totalQuestions || stats.total_questions || 1;

  const Badge = ({ text, color }: { text: string; color: string }) => (
    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${color}`}>{text}</span>
  );

  const Row = ({ label, value }: { label: string; value: any }) => (
    <div className="flex justify-between items-center p-2 bg-white rounded-lg border">
      <span className="text-sm text-gray-600">{label}</span>
      <span className="font-semibold text-primary text-sm">{value}</span>
    </div>
  );

  const RelevanceBadge = ({ level }: { level: string }) => {
    const color =
      level === 'Tinggi' ? 'bg-green-100 text-green-700' :
      level === 'Sedang' ? 'bg-yellow-100 text-yellow-700' :
      'bg-red-100 text-red-700';
    return <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${color}`}>{level}</span>;
  };

  const renderContent = () => {
    switch (type) {

      // ── DIMENSI 1: TAKSONOMI BLOOM (Point 3) ──────────────────────────────
      case 'bloom': {
        const bd = stats.bloomData;
        const dist = stats.bloomDistribution || {};
        const hotsCount = stats.hotsCount || 0;
        const lotsCount = stats.lotsCount || 0;
        const hotsPct = stats.hotsPercentage || 0;
        const lotsPct = stats.lotsPercentage || (100 - hotsPct);
        const validation = bd?.llm_validation;
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Distribusi C1–C6</h4>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(dist).map(([level, count]) => {
                    const isHots = ['C4','C5','C6'].includes(level);
                    return (
                      <div key={level} className="flex justify-between p-2 bg-white rounded-lg border">
                        <span className="text-sm">{level} <span className={`text-xs ${isHots ? 'text-green-600' : 'text-blue-500'}`}>({isHots ? 'HOTS' : 'LOTS'})</span></span>
                        <span className="font-semibold text-primary text-sm">{count as number}</span>
                      </div>
                    );
                  })}
                </div>
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">HOTS vs LOTS</h4>
                <div className="space-y-2">
                  <Row label=" HOTS (C4-C6)" value={`${hotsCount} soal (${hotsPct}%)`} />
                  <Row label=" LOTS (C1-C3)" value={`${lotsCount} soal (${lotsPct}%)`} />
                  <Row label="Rata-rata Level" value={stats.avgBloom || stats.avg_bloom || 'C3'} />
                  <p className="text-sm mt-2 p-2 bg-white rounded border">
                    {bd?.recommendation || (hotsPct >= 40 ? ' Distribusi HOTS baik' : '⚠ Tambahkan soal C4-C6')}
                  </p>
                </div>
              </Card>
            </div>
            {validation && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> Validasi Level Bloom oleh LLM (Point 3)</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mb-3">
                  <Row label="Total" value={validation.total} />
                  <Row label=" Sesuai" value={validation.valid_count} />
                  <Row label=" Tidak Sesuai" value={validation.invalid_count} />
                  <Row label="Akurasi" value={`${validation.accuracy_rate}%`} />
                </div>
                {validation.mismatches?.length > 0 && (
                  <div className="space-y-1">
                    <p className="text-sm font-semibold text-red-600 mb-2">Soal yang level Bloom-nya tidak sesuai:</p>
                    {validation.mismatches.map((m: any, i: number) => (
                      <div key={i} className="text-xs p-2 bg-red-50 border border-red-200 rounded">
                        Soal #{m.number} — diklaim <strong>{m.claimed}</strong>, sebenarnya <strong>{m.actual}</strong>. {m.suggestion}
                      </div>
                    ))}
                  </div>
                )}
                <p className="text-sm mt-2 text-gray-600">{validation.recommendation}</p>
              </Card>
            )}
          </div>
        );
      }

      // ── DIMENSI 2: ESTIMASI KESULITAN (Point 2) ───────────────────────────
      case 'difficulty': {
        const dd = stats.difficultyData;
        const dist = stats.difficultyDistribution || {};
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Distribusi Kesulitan</h4>
                <div className="space-y-2">
                  {Object.entries(dist).map(([d, count]) => (
                    <Row key={d} label={d} value={`${count} soal (${total > 0 ? Math.round((count as number / total) * 100) : 0}%)`} />
                  ))}
                  <Row label="Ideal" value="20-30% Rendah · 40-60% Sedang · 20-30% Tinggi" />
                </div>
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> Audit LLM (Point 2)</h4>
                {dd ? (
                  <div className="space-y-2">
                    <Row label="Skor Rata-rata" value={`${dd.avg_difficulty_score}/10`} />
                    <Row label="Level Estimasi" value={dd.estimated_level || '-'} />
                    {dd.llm_distribution && Object.entries(dd.llm_distribution).map(([k, v]) => (
                      <Row key={k} label={`LLM: ${k}`} value={`${v} soal`} />
                    ))}
                    <p className="text-sm p-2 bg-white rounded border">{dd.recommendation}</p>
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Klik "Analisis dengan LLM" untuk audit kesulitan</p>
                )}
              </Card>
            </div>
            {dd?.llm_results?.length > 0 && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Detail per Soal (Profil Kemampuan Siswa)</h4>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {dd.llm_results.map((r: any, i: number) => (
                    <div key={i} className="p-2 bg-white rounded border text-sm">
                      <span className="font-semibold">Soal #{r.question_number}</span> —{' '}
                      <Badge text={r.difficulty_level} color={r.difficulty_level === 'Tinggi' ? 'bg-red-100 text-red-700' : r.difficulty_level === 'Sedang' ? 'bg-yellow-100 text-yellow-700' : 'bg-green-100 text-green-700'} />{' '}
                      Skor: {r.difficulty_score}/10 · {r.cognitive_load} · {r.estimated_completion_time}
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        );
      }

      // ── DIMENSI 3: KOMPLEKSITAS KOGNITIF (Point 1) ────────────────────────
      case 'complexity': {
        const cd = stats.complexityData;
        const dist = stats.complexityDistribution || {};
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Distribusi Kompleksitas Kognitif</h4>
                <div className="space-y-2">
                  {Object.entries(dist).map(([c, count]) => (
                    <Row key={c} label={c} value={`${count} soal (${total > 0 ? Math.round((count as number / total) * 100) : 0}%)`} />
                  ))}
                </div>
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Cognitive Load Theory</h4>
                {cd ? (
                  <div className="space-y-2">
                    <Row label="Skor Rata-rata" value={`${cd.avg_complexity_score}/100`} />
                    <Row label="Status" value={cd.overall_status} />
                    <p className="text-xs text-gray-500 mt-1">{cd.cognitive_load_theory}</p>
                    {cd.recommendations?.map((r: string, i: number) => (
                      <p key={i} className="text-sm p-2 bg-white rounded border">{r}</p>
                    ))}
                  </div>
                ) : (
                  <div className="space-y-2 text-sm">
                    <p><strong>Sederhana (C1-C2):</strong> Recall dan pemahaman dasar</p>
                    <p><strong>Menengah (C3-C4):</strong> Aplikasi dan analisis</p>
                    <p><strong>Kompleks (C5-C6):</strong> Evaluasi dan kreasi</p>
                  </div>
                )}
              </Card>
            </div>
          </div>
        );
      }

      // ── DIMENSI 4: LINGUISTIK (Point 1) ───────────────────────────────────
      case 'linguistic': {
        const ld = stats.linguisticData;
        const ls = stats.linguisticStats || {};
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Statistik Linguistik</h4>
                <div className="space-y-2">
                  <Row label="Rata-rata kata/soal" value={`${ld?.avg_word_count || ls.avgWordCount || 0} kata`} />
                  <Row label="Soal terpendek" value={`${ld?.min_word_count || ls.minWordCount || 0} kata`} />
                  <Row label="Soal terpanjang" value={`${ld?.max_word_count || ls.maxWordCount || 0} kata`} />
                  <Row label="Skor Linguistik" value={ld ? `${ld.avg_linguistic_score}/100` : '-'} />
                  <Row label="Jenjang" value={ld?.education_level || '-'} />
                </div>
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Distribusi & Kompleksitas</h4>
                {ld ? (
                  <div className="space-y-2">
                    {ld.length_distribution && Object.entries(ld.length_distribution).map(([k, v]) => (
                      <Row key={k} label={`Panjang ${k}`} value={`${v} soal`} />
                    ))}
                    {ld.complexity_distribution && Object.entries(ld.complexity_distribution).map(([k, v]) => (
                      <Row key={k} label={`Linguistik ${k}`} value={`${v} soal`} />
                    ))}
                    <p className="text-sm p-2 bg-white rounded border">{ld.overall_status}</p>
                    {ld.recommendations?.map((r: string, i: number) => (
                      <p key={i} className="text-sm p-2 bg-white rounded border">{r}</p>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Klik "Analisis dengan LLM" untuk analisis lengkap</p>
                )}
              </Card>
            </div>
          </div>
        );
      }

      // ── DIMENSI 5: AMBIGUITAS (Point 4) ───────────────────────────────────
      case 'ambiguity': {
        const ad = stats.ambiguityData;
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Hasil Deteksi Ambiguitas</h4>
                {ad ? (
                  <div className="space-y-2">
                    <Row label="Skor Kejelasan" value={`${ad.clarity_score}/100`} />
                    <Row label=" Soal Jelas" value={`${ad.clear_count} soal`} />
                    <Row label="⚠ Soal Ambigu" value={`${ad.vague_count} soal`} />
                    <Row label=" Bias Terdeteksi" value={`${ad.bias_detected_count} soal`} />
                    <p className="text-sm p-2 bg-white rounded border">{ad.recommendation}</p>
                    <p className="text-sm p-2 bg-white rounded border">{ad.bias_summary}</p>
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Klik "Analisis dengan LLM" untuk deteksi ambiguitas</p>
                )}
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Metode Cross-Verification LLM</h4>
                <div className="space-y-2 text-sm">
                  <p><strong>Rule-based:</strong> Deteksi kata ambigu dan kata kerja tidak operasional</p>
                  <p><strong>LLM Qwen:</strong> Cross-verify ambiguitas, bias kognitif, kejelasan instruksi</p>
                  <p><strong>Combined Score:</strong> Rata-rata rule + LLM untuk akurasi lebih tinggi</p>
                </div>
              </Card>
            </div>
            {ad?.results?.length > 0 && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Detail per Soal</h4>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {ad.results.map((r: any, i: number) => (
                    <div key={i} className="p-2 bg-white rounded border text-sm">
                      <div className="flex justify-between mb-1">
                        <span className="font-semibold">Soal #{r.question_number}</span>
                        <Badge text={r.overall_quality || '-'} color={r.clarity_score >= 80 ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'} />
                      </div>
                      <p className="text-xs text-gray-500">{r.question_preview}</p>
                      {r.issues?.length > 0 && <p className="text-xs text-red-600 mt-1">⚠ {r.issues[0]}</p>}
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        );
      }

      // ── DIMENSI : ITEM REVIEW SNP + LLM (Point 5) ────────────────────────
      case 'review': {
        const rd = stats.itemReviewData;
        const llmReview = rd?.llm_review;
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">SNP Review (Permendikbud 23/2016)</h4>
                {rd ? (
                  <div className="space-y-2">
                    <Row label="Skor SNP Rata-rata" value={`${rd.avg_snp_score}/100`} />
                    <Row label=" Memenuhi SNP" value={`${rd.summary?.meets_snp} soal`} />
                    <Row label="⚠ Perlu Perbaikan" value={`${rd.summary?.needs_improvement} soal`} />
                    {rd.grade_distribution && Object.entries(rd.grade_distribution).map(([g, v]) => (
                      <Row key={g} label={`Grade ${g}`} value={`${v} soal`} />
                    ))}
                    <p className="text-sm p-2 bg-white rounded border">{rd.summary?.overall_status}</p>
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Klik "Analisis dengan LLM" untuk review SNP</p>
                )}
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> LLM Comprehensive Review</h4>
                {llmReview ? (
                  <div className="space-y-2">
                    <Row label="Skor Rata-rata" value={`${llmReview.avg_score}/100`} />
                    <Row label=" Siap Digunakan" value={`${llmReview.ready_to_use} soal (${llmReview.ready_percentage}%)`} />
                    <Row label="✏ Perlu Revisi" value={`${llmReview.needs_revision} soal`} />
                    <p className="text-sm p-2 bg-white rounded border">{llmReview.summary?.typo_summary}</p>
                    <p className="text-sm p-2 bg-white rounded border">{llmReview.summary?.rewrite_summary}</p>
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Klik "Analisis dengan LLM" untuk review komprehensif</p>
                )}
              </Card>
            </div>
            {llmReview?.rewrites_needed?.length > 0 && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">✏ Saran Penulisan Ulang Soal</h4>
                <div className="space-y-3 max-h-72 overflow-y-auto">
                  {llmReview.rewrites_needed.map((r: any, i: number) => (
                    <div key={i} className="p-3 bg-white rounded border">
                      <p className="font-semibold text-sm mb-1">Soal #{r.question_number}</p>
                      <p className="text-xs text-red-600 mb-2">Issues: {r.original_issues?.join(', ')}</p>
                      <p className="text-sm text-green-700 bg-green-50 p-2 rounded">💡 {r.suggested_rewrite}</p>
                    </div>
                  ))}
                </div>
              </Card>
            )}
            {llmReview?.typos_found?.length > 0 && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> Typo Terdeteksi</h4>
                <div className="space-y-1">
                  {llmReview.typos_found.map((t: any, i: number) => (
                    <div key={i} className="p-2 bg-red-50 border border-red-200 rounded text-sm">
                      Soal #{t.question_number}: <strong>{t.typos.join(', ')}</strong>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        );
      }

      // ── DIMENSI 7: REKOMENDASI FEEDBACK LOOP LLM (Point 7) ────────────────
      case 'recommendation': {
        const recData = stats.recommendationData;
        const llmFeedback = recData?.llm_feedback;
        const improvement = recData?.improvement;
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Distribusi Aktual vs Ideal</h4>
                {recData ? (
                  <div className="space-y-2">
                    <Row label="Jenjang" value={recData.education_level || '-'} />
                    <Row label="HOTS Aktual" value={`${recData.current_distribution?.hots_percentage}%`} />
                    <Row label="HOTS Target" value={`${recData.ideal_distribution?.hots_target}%`} />
                    <Row label="LOTS Aktual" value={`${recData.current_distribution?.lots_percentage}%`} />
                    <Row label="Gap HOTS" value={`${recData.gap_analysis?.hots_gap > 0 ? '+' : ''}${recData.gap_analysis?.hots_gap}%`} />
                    <p className="text-sm p-2 bg-white rounded border">{recData.feedback_summary}</p>
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">Klik "Analisis dengan LLM" untuk feedback loop</p>
                )}
              </Card>
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3">Feedback LLM Qwen</h4>
                {llmFeedback ? (
                  <div className="space-y-2">
                    <p className="text-sm font-medium">{llmFeedback.overall_assessment}</p>
                    <p className="text-sm"><strong>Keseimbangan:</strong>{' '}
                      <Badge text={llmFeedback.cognitive_balance} color={llmFeedback.cognitive_balance === 'Baik' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'} />
                    </p>
                    {llmFeedback.strengths?.map((s: string, i: number) => (
                      <p key={i} className="text-xs text-gray-600">✅ {s}</p>
                    ))}
                    {llmFeedback.weaknesses?.map((w: string, i: number) => (
                      <p key={i} className="text-xs text-gray-600">⚠ {w}</p>
                    ))}
                  </div>
                ) : (
                  <div className="space-y-2">
                    {(stats.recommendations || []).map((rec: string, idx: number) => (
                      <p key={idx} className="text-sm p-2 bg-white rounded border">{rec}</p>
                    ))}
                  </div>
                )}
              </Card>
            </div>
            {llmFeedback?.recommendations?.length > 0 && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> Rekomendasi Detail dari LLM</h4>
                <div className="space-y-2">
                  {llmFeedback.recommendations.map((r: any, i: number) => (
                    <div key={i} className="p-3 bg-white rounded border">
                      <div className="flex justify-between mb-1">
                        <span className="text-sm font-semibold">{r.category}</span>
                        <Badge text={r.priority} color={r.priority === 'Tinggi' ? 'bg-red-100 text-red-700' : r.priority === 'Sedang' ? 'bg-yellow-100 text-yellow-700' : 'bg-blue-100 text-blue-700'} />
                      </div>
                      <p className="text-sm text-gray-700">{r.action}</p>
                      <p className="text-xs text-gray-500 mt-1">{r.reason}</p>
                    </div>
                  ))}
                </div>
              </Card>
            )}
            {improvement?.next_iteration && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> Saran Generate Soal Berikutnya</h4>
                <div className="space-y-2">
                  <Row label="Fokus Level Bloom" value={improvement.next_iteration.suggested_bloom_focus?.join(', ')} />
                  <Row label="Jumlah Soal" value={improvement.next_iteration.suggested_count} />
                  <Row label="Prioritas" value={improvement.priority} />
                  <Row label="Improvement Score" value={`${improvement.improvement_score}/100`} />
                </div>
              </Card>
            )}
            {recData?.action_items?.length > 0 && (
              <Card className="p-5 bg-light">
                <h4 className="font-semibold text-primary mb-3"> Action Items</h4>
                <div className="space-y-1">
                  {recData.action_items.map((item: string, i: number) => (
                    <p key={i} className="text-sm p-2 bg-white rounded border">→ {item}</p>
                  ))}
                </div>
              </Card>
            )}
          </div>
        );
      }

      // ── EVALUASI SEMANTIK (Sentence Transformers) ─────────────────────────
      case 'semantic': {
        const sd = stats.semanticData;
        return (
          <div className="space-y-4">
            {!sd ? (
              <div className="p-8 bg-light rounded-xl text-center">
                <Layers className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500 font-medium">Klik "Analisis dengan LLM" untuk evaluasi semantik</p>
                <p className="text-xs text-gray-400 mt-1">Model: paraphrase-multilingual-MiniLM-L12-v2 · Cosine Similarity</p>
              </div>
            ) : (
              <>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Card className="p-5 bg-light">
                    <h4 className="font-semibold text-primary mb-3">Relevansi Soal vs Materi</h4>
                    <div className="space-y-2">
                      <Row label="Total Soal" value={sd.total} />
                      <Row label="Skor Relevansi Rata-rata" value={sd.avg_relevance_score ? `${(sd.avg_relevance_score * 100).toFixed(1)}%` : 'N/A'} />
                      {sd.relevance_distribution && Object.entries(sd.relevance_distribution).map(([k, v]) => (
                        <div key={k} className="flex justify-between items-center p-2 bg-white rounded-lg border">
                          <span className="text-sm text-gray-600 flex items-center gap-2">
                            <RelevanceBadge level={k} /> {k}
                          </span>
                          <span className="font-semibold text-primary text-sm">{v as number} soal</span>
                        </div>
                      ))}
                      <p className="text-sm p-2 bg-white rounded border">{sd.recommendation}</p>
                    </div>
                  </Card>
                  <Card className="p-5 bg-light">
                    <h4 className="font-semibold text-primary mb-3">Deteksi Duplikat Antar Soal</h4>
                    {sd.duplicate_analysis ? (
                      <div className="space-y-2">
                        <Row label="Total Pasang Dicek" value={sd.duplicate_analysis.total_pairs_checked} />
                        <Row label=" Soal Unik" value={sd.duplicate_analysis.unique_count} />
                        <Row label="⚠ Duplikat/Mirip" value={sd.duplicate_analysis.duplicate_count} />
                        <p className="text-sm p-2 bg-white rounded border">{sd.duplicate_analysis.recommendation}</p>
                      </div>
                    ) : (
                      <p className="text-sm text-gray-500">Tidak ada data</p>
                    )}
                  </Card>
                </div>

                <Card className="p-5 bg-light">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <p className="text-sm p-3 bg-white rounded border">{sd.overall_status}</p>
                    <p className="text-xs p-3 bg-white rounded border text-gray-500">
                      Model: paraphrase-multilingual-MiniLM-L12-v2 · Threshold duplikat: 85% · Relevansi tinggi: ≥60%
                    </p>
                  </div>
                </Card>

                {sd.duplicate_analysis?.duplicates_found?.length > 0 && (
                  <Card className="p-5 bg-light">
                    <h4 className="font-semibold text-primary mb-3">⚠ Pasang Soal yang Mirip/Duplikat</h4>
                    <div className="space-y-2">
                      {sd.duplicate_analysis.duplicates_found.map((d: any, i: number) => (
                        <div key={i} className="p-3 bg-red-50 border border-red-200 rounded text-sm">
                          <div className="flex justify-between items-center">
                            <span>Soal #{d.question_1} dan Soal #{d.question_2}</span>
                            <Badge text={d.level} color={d.level === 'Duplikat' ? 'bg-red-200 text-red-800' : 'bg-orange-100 text-orange-700'} />
                          </div>
                          <p className="text-xs text-gray-500 mt-1">Similarity: {(d.similarity_score * 100).toFixed(1)}%</p>
                        </div>
                      ))}
                    </div>
                  </Card>
                )}

                {/* ChromaDB History Stats */}
                <Card className="p-5 bg-light">
                  <h4 className="font-semibold text-primary mb-3"> Vector Database (ChromaDB)</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <Row label="Total Soal di History" value={sd.vector_db_stats?.total_questions || 0} />
                    <Row label="Status" value={sd.vector_db_stats?.status || '-'} />
                  </div>
                  {sd.history_duplicate_analysis && (
                    <div className="mt-3">
                      <p className="text-sm p-2 bg-white rounded border">{sd.history_duplicate_analysis.recommendation}</p>
                      {sd.history_duplicate_analysis.duplicates_with_history?.length > 0 && (
                        <div className="space-y-2 mt-2">
                          <p className="text-xs font-semibold text-red-600">Soal mirip dengan history:</p>
                          {sd.history_duplicate_analysis.duplicates_with_history.map((d: any, i: number) => (
                            <div key={i} className="p-2 bg-orange-50 border border-orange-200 rounded text-xs">
                              <p>Soal #{d.new_question_number} mirip ({d.similarity_score}%) dengan soal dari {d.history_subject} {d.history_level} {d.history_grade}</p>
                              <p className="text-gray-500 mt-1">History: {d.similar_from_history}</p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                  {sd.store_result?.status && (
                    <p className="text-xs text-gray-500 mt-2">{sd.store_result.status} ({sd.store_result.stored} soal)</p>
                  )}
                </Card>

                {sd.results?.length > 0 && (
                  <Card className="p-5 bg-light">
                    <h4 className="font-semibold text-primary mb-3">Detail Relevansi per Soal</h4>
                    <div className="space-y-2 max-h-72 overflow-y-auto">
                      {sd.results.map((r: any, i: number) => (
                        <div key={i} className="p-3 bg-white rounded border">
                          <div className="flex justify-between items-center mb-1">
                            <span className="font-semibold text-sm">Soal #{r.question_number}</span>
                            <div className="flex items-center gap-2">
                              <RelevanceBadge level={r.relevance_level} />
                              <span className="text-xs text-gray-500">{(r.relevance_score * 100).toFixed(1)}%</span>
                            </div>
                          </div>
                          <p className="text-xs text-gray-500">{r.question_preview}</p>
                          <p className="text-xs mt-1 text-gray-600">{r.status}</p>
                        </div>
                      ))}
                    </div>
                  </Card>
                )}
              </>
            )}
          </div>
        );
      }

      default:
        return (
          <Card className="p-6 bg-light">
            <p className="text-gray-600">Konten analisis tidak ditemukan.</p>
          </Card>
        );
    }
  };

  return <div className="analysis-details">{renderContent()}</div>;
}