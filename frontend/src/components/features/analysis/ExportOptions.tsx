'use client';
import { FileText, FileSpreadsheet, FileJson, Download } from 'lucide-react';
import { Card } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { useAppStore } from '@/store/useAppStore';
import { useAnalysis } from '@/hooks/useAnalysis';

const exportFormats = [
  { format: 'pdf', label: 'PDF', icon: FileText },
  { format: 'word', label: 'Word', icon: FileText },
  { format: 'excel', label: 'Excel', icon: FileSpreadsheet },
  { format: 'json', label: 'JSON', icon: FileJson },
];

export function ExportOptions() {
  const { generatedQuestions } = useAppStore();
  const { stats } = useAnalysis();

  const handleExportJSON = () => {
    const data = {
      exportDate: new Date().toISOString(),
      totalQuestions: generatedQuestions.length,
      stats,
      questions: generatedQuestions,
    };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `eduassist-analisis-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleExportCSV = () => {
    const headers = ['No', 'Soal', 'Mapel', 'Level', 'Kelas', 'Bloom', 'Kesulitan', 'Kompleksitas', 'Jumlah Kata', 'Skor Kualitas'];
    const rows = generatedQuestions.map((q, i) => [
      i + 1,
      `"${q.text.replace(/"/g, '""')}"`,
      q.subject,
      q.level,
      q.grade,
      q.bloom_level,
      q.difficulty,
      q.complexity,
      q.word_count,
      q.quality_score,
    ]);
    const csv = [headers, ...rows].map(r => r.join(',')).join('\n');
    const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `eduassist-soal-${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleExportHTML = (format: 'pdf' | 'word') => {
    const bloomRows = Object.entries(stats.bloomDistribution)
      .map(([level, count]) => `<tr><td>${level}</td><td>${count} soal</td></tr>`)
      .join('');

    const diffRows = Object.entries(stats.difficultyDistribution)
      .map(([diff, count]) => `<tr><td>${diff}</td><td>${count} soal</td></tr>`)
      .join('');

    const questionRows = generatedQuestions
      .map((q, i) => `
        <tr>
          <td>${i + 1}</td>
          <td>${q.text}</td>
          <td>${q.bloom_level}</td>
          <td>${q.difficulty}</td>
          <td>${q.quality_score}%</td>
        </tr>`)
      .join('');

    const html = `
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Laporan Analisis EduAssist</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 40px; color: #333; }
    h1 { color: #6c63ff; border-bottom: 2px solid #6c63ff; padding-bottom: 10px; }
    h2 { color: #444; margin-top: 30px; }
    table { width: 100%; border-collapse: collapse; margin-top: 15px; }
    th { background: #6c63ff; color: white; padding: 10px; text-align: left; }
    td { padding: 8px 10px; border-bottom: 1px solid #eee; }
    tr:nth-child(even) { background: #f9f9f9; }
    .stat-box { display: inline-block; background: #f0eeff; border-radius: 8px; padding: 15px 25px; margin: 10px; text-align: center; }
    .stat-value { font-size: 2rem; font-weight: bold; color: #6c63ff; }
    .stat-label { color: #666; font-size: 0.9rem; }
    .footer { margin-top: 40px; color: #999; font-size: 0.8rem; border-top: 1px solid #eee; padding-top: 10px; }
  </style>
</head>
<body>
  <h1>📊 Laporan Analisis Soal EduAssist</h1>
  <p>Tanggal: ${new Date().toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}</p>

  <h2>Ringkasan</h2>
  <div>
    <div class="stat-box">
      <div class="stat-value">${generatedQuestions.length}</div>
      <div class="stat-label">Total Soal</div>
    </div>
    <div class="stat-box">
      <div class="stat-value">${stats.avgBloom}</div>
      <div class="stat-label">Rata-rata Bloom</div>
    </div>
    <div class="stat-box">
      <div class="stat-value">${stats.avgDifficulty}</div>
      <div class="stat-label">Kesulitan Rata-rata</div>
    </div>
    <div class="stat-box">
      <div class="stat-value">${stats.qualityScore}%</div>
      <div class="stat-label">Skor Kualitas</div>
    </div>
    <div class="stat-box">
      <div class="stat-value">${stats.hotsPercentage}%</div>
      <div class="stat-label">Proporsi HOTS</div>
    </div>
  </div>

  <h2>Distribusi Taksonomi Bloom</h2>
  <table>
    <tr><th>Level Bloom</th><th>Jumlah Soal</th></tr>
    ${bloomRows}
  </table>

  <h2>Distribusi Tingkat Kesulitan</h2>
  <table>
    <tr><th>Kesulitan</th><th>Jumlah Soal</th></tr>
    ${diffRows}
  </table>

  <h2>Rekomendasi</h2>
  <ul>
    ${(stats.recommendations || []).map((r: string) => `<li>${r}</li>`).join('')}
  </ul>

  <h2>Daftar Soal</h2>
  <table>
    <tr>
      <th>No</th>
      <th>Soal</th>
      <th>Bloom</th>
      <th>Kesulitan</th>
      <th>Kualitas</th>
    </tr>
    ${questionRows}
  </table>

  <div class="footer">
    <p>Digenerate oleh EduAssist — AI Generator & Analisis Soal HOTS</p>
  </div>
</body>
</html>`;

    const blob = new Blob([html], {
      type: format === 'word'
        ? 'application/msword'
        : 'text/html',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = format === 'word'
      ? `eduassist-laporan-${Date.now()}.doc`
      : `eduassist-laporan-${Date.now()}.html`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleExport = (format: string) => {
    if (generatedQuestions.length === 0) {
      alert('Belum ada soal yang digenerate. Generate soal terlebih dahulu.');
      return;
    }
    switch (format) {
      case 'json':
        handleExportJSON();
        break;
      case 'excel':
        handleExportCSV();
        break;
      case 'pdf':
        handleExportHTML('pdf');
        break;
      case 'word':
        handleExportHTML('word');
        break;
    }
  };

  return (
    <Card className="p-8">
      <h3 className="flex items-center gap-3 text-xl font-semibold text-dark mb-2">
        <Download className="w-6 h-6 text-primary" />
        Export Laporan Analisis
      </h3>
      <p className="text-gray-500 text-sm mb-6">
        {generatedQuestions.length > 0
          ? `${generatedQuestions.length} soal siap diexport`
          : 'Generate soal terlebih dahulu'}
      </p>
      <div className="flex flex-wrap gap-4">
        {exportFormats.map((item) => (
          <Button
            key={item.format}
            variant="secondary"
            onClick={() => handleExport(item.format)}
            className="flex-1 min-w-[120px]"
            disabled={generatedQuestions.length === 0}
          >
            <item.icon className="w-5 h-5" />
            {item.label}
          </Button>
        ))}
      </div>
    </Card>
  );
}