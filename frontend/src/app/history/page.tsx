// frontend/src/app/history/page.tsx
'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthGuard } from '@/hooks/useAuthGuard';
import { getSessions, getSessionDetail, deleteSession, getHistoryStats } from '@/lib/api';
import { useAppStore } from '@/store/useAppStore';
import { Clock, BookOpen, Trash2, Eye, BarChart2, ChevronRight, Search } from 'lucide-react';

interface Session {
  id: number;
  title: string;
  subject: string;
  level: string;
  grade: string;
  bloom_level: string;
  question_count: number;
  material_preview: string;
  created_at: string;
}

interface SessionDetail extends Session {
  questions: any[];
}

const LEVEL_LABEL: Record<string, string> = {
  sd: 'SD', smp: 'SMP', sma: 'SMA', smk: 'SMK'
};

const BLOOM_COLOR: Record<string, string> = {
  C1: 'bg-gray-100 text-gray-600',
  C2: 'bg-blue-100 text-blue-600',
  C3: 'bg-green-100 text-green-600',
  C4: 'bg-yellow-100 text-yellow-700',
  C5: 'bg-orange-100 text-orange-700',
  C6: 'bg-red-100 text-red-700',
  mixed: 'bg-purple-100 text-purple-700',
};

export default function HistoryPage() {
  const { isAuthenticated } = useAuthGuard();
  const router = useRouter();
  const { setGeneratedQuestions, setSettings } = useAppStore();

  if (!isAuthenticated) return null;

  const [sessions, setSessions] = useState<Session[]>([]);
  const [stats, setStats] = useState({ total_sessions: 0, total_questions: 0 });
  const [selectedSession, setSelectedSession] = useState<SessionDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [search, setSearch] = useState('');
  const [deleteConfirm, setDeleteConfirm] = useState<number | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [sessionsData, statsData] = await Promise.all([
        getSessions(),
        getHistoryStats(),
      ]);
      setSessions(sessionsData);
      setStats(statsData);
    } catch (err) {
      console.error('Gagal ambil history:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetail = async (sessionId: number) => {
    setDetailLoading(true);
    try {
      const detail = await getSessionDetail(sessionId);
      setSelectedSession(detail);
    } catch (err) {
      console.error('Gagal ambil detail:', err);
    } finally {
      setDetailLoading(false);
    }
  };

  const handleLoadToAnalysis = (session: SessionDetail) => {
    const questions = session.questions.map(q => ({
      id: String(q.id ?? Math.random()),
      number: q.number ?? 0,
      text: q.text ?? '',
      subject: session.subject ?? '',
      subject_code: (session as any).subject_code ?? '',
      level: session.level ?? 'sma',
      grade: session.grade ?? '10',
      bloom_level: q.bloom_level ?? 'C3',
      difficulty: q.difficulty ?? 'Sedang',
      complexity: q.complexity ?? 'Menengah',
      word_count: q.word_count ?? 0,
      quality_score: q.quality_score ?? 80,
      created_at: q.created_at ?? new Date().toISOString(),
      last_edited: q.last_edited ?? null,
    }));
    setGeneratedQuestions(questions);
    router.push('/analyses');
  };

  const handleDelete = async (sessionId: number) => {
    try {
      await deleteSession(sessionId);
      setSessions(prev => prev.filter(s => s.id !== sessionId));
      if (selectedSession?.id === sessionId) setSelectedSession(null);
      setDeleteConfirm(null);
      // Update stats
      setStats(prev => ({
        ...prev,
        total_sessions: prev.total_sessions - 1,
      }));
    } catch (err) {
      console.error('Gagal hapus:', err);
    }
  };

  const filtered = sessions.filter(s =>
    s.title?.toLowerCase().includes(search.toLowerCase()) ||
    s.subject?.toLowerCase().includes(search.toLowerCase())
  );

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('id-ID', {
      day: 'numeric', month: 'short', year: 'numeric',
      hour: '2-digit', minute: '2-digit'
    });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">

        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-dark mb-2">History Soal</h1>
          <p className="text-gray-500">Riwayat semua sesi generate soal yang pernah dibuat</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {[
            { label: 'Total Sesi', value: stats.total_sessions, icon: Clock, color: 'text-blue-500' },
            { label: 'Total Soal', value: stats.total_questions, icon: BookOpen, color: 'text-green-500' },
          ].map((s, i) => (
            <div key={i} className="bg-white rounded-xl p-5 shadow-sm border">
              <s.icon className={`w-6 h-6 ${s.color} mb-2`} />
              <p className="text-2xl font-bold text-dark">{s.value}</p>
              <p className="text-sm text-gray-500">{s.label}</p>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          {/* List Sesi */}
          <div className="bg-white rounded-2xl shadow-sm border">
            <div className="p-5 border-b">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Cari sesi..."
                  value={search}
                  onChange={e => setSearch(e.target.value)}
                  className="w-full pl-10 pr-4 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30"
                />
              </div>
            </div>

            <div className="divide-y max-h-[600px] overflow-y-auto">
              {loading ? (
                <div className="p-8 text-center text-gray-400">
                  <div className="animate-spin w-8 h-8 border-4 border-primary border-t-transparent rounded-full mx-auto mb-3" />
                  Memuat history...
                </div>
              ) : filtered.length === 0 ? (
                <div className="p-8 text-center text-gray-400">
                  <BookOpen className="w-12 h-12 mx-auto mb-3 opacity-30" />
                  <p className="font-medium">Belum ada history</p>
                  <p className="text-sm mt-1">Generate soal dulu untuk melihat history</p>
                </div>
              ) : (
                filtered.map(session => (
                  <div
                    key={session.id}
                    onClick={() => handleViewDetail(session.id)}
                    className={`p-4 cursor-pointer hover:bg-gray-50 transition-colors ${selectedSession?.id === session.id ? 'bg-primary/5 border-l-4 border-primary' : ''}`}
                  >
                    <div className="flex justify-between items-start gap-2">
                      <div className="flex-1 min-w-0">
                        <p className="font-semibold text-dark text-sm truncate">{session.title}</p>
                        <div className="flex items-center gap-2 mt-1 flex-wrap">
                          <span className="text-xs text-gray-500">{LEVEL_LABEL[session.level]} Kelas {session.grade}</span>
                          <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${BLOOM_COLOR[session.bloom_level] || 'bg-gray-100 text-gray-600'}`}>
                            {session.bloom_level}
                          </span>
                          <span className="text-xs text-gray-400">{session.question_count} soal</span>
                        </div>
                        <p className="text-xs text-gray-400 mt-1">{formatDate(session.created_at)}</p>
                      </div>
                      <div className="flex items-center gap-1 shrink-0">
                        {deleteConfirm === session.id ? (
                          <div className="flex gap-1">
                            <button
                              onClick={e => { e.stopPropagation(); handleDelete(session.id); }}
                              className="px-2 py-1 bg-red-500 text-white text-xs rounded-lg"
                            >Hapus</button>
                            <button
                              onClick={e => { e.stopPropagation(); setDeleteConfirm(null); }}
                              className="px-2 py-1 bg-gray-200 text-xs rounded-lg"
                            >Batal</button>
                          </div>
                        ) : (
                          <button
                            onClick={e => { e.stopPropagation(); setDeleteConfirm(session.id); }}
                            className="p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                        <ChevronRight className="w-4 h-4 text-gray-300" />
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Detail Sesi */}
          <div className="bg-white rounded-2xl shadow-sm border">
            {detailLoading ? (
              <div className="p-8 text-center text-gray-400">
                <div className="animate-spin w-8 h-8 border-4 border-primary border-t-transparent rounded-full mx-auto mb-3" />
                Memuat detail...
              </div>
            ) : !selectedSession ? (
              <div className="p-8 text-center text-gray-400 h-full flex flex-col items-center justify-center">
                <Eye className="w-12 h-12 mx-auto mb-3 opacity-30" />
                <p className="font-medium">Pilih sesi untuk melihat detail</p>
                <p className="text-sm mt-1">Klik salah satu sesi di sebelah kiri</p>
              </div>
            ) : (
              <div className="flex flex-col h-full">
                {/* Header detail */}
                <div className="p-5 border-b">
                  <h3 className="font-bold text-dark text-lg mb-1">{selectedSession.title}</h3>
                  <p className="text-sm text-gray-500">{selectedSession.question_count} soal · {formatDate(selectedSession.created_at)}</p>
                  {selectedSession.material_preview && (
                    <p className="text-xs text-gray-400 mt-2 bg-gray-50 p-2 rounded-lg line-clamp-2">
                      📄 {selectedSession.material_preview}...
                    </p>
                  )}
                  <button
                    onClick={() => handleLoadToAnalysis(selectedSession)}
                    className="mt-3 w-full px-4 py-2.5 bg-primary text-white rounded-xl text-sm font-medium hover:bg-primary/90 flex items-center justify-center gap-2 transition-colors"
                  >
                    <BarChart2 className="w-4 h-4" />
                    Load ke Analisis
                  </button>
                </div>

                {/* List soal */}
                <div className="divide-y max-h-[450px] overflow-y-auto">
                  {selectedSession.questions.map((q, i) => (
                    <div key={i} className="p-4">
                      <div className="flex justify-between items-start gap-2 mb-1">
                        <span className="text-xs font-bold text-primary">#{q.number}</span>
                        <div className="flex gap-1">
                          <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${BLOOM_COLOR[q.bloom_level] || 'bg-gray-100 text-gray-600'}`}>
                            {q.bloom_level}
                          </span>
                          <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                            q.difficulty === 'Tinggi' ? 'bg-red-100 text-red-600' :
                            q.difficulty === 'Sedang' ? 'bg-yellow-100 text-yellow-700' :
                            'bg-green-100 text-green-600'
                          }`}>
                            {q.difficulty}
                          </span>
                        </div>
                      </div>
                      <p className="text-sm text-gray-700 leading-relaxed">{q.text}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}