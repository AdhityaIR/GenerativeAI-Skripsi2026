"use client";

import { useAuthGuard } from '@/hooks/useAuthGuard';
import { useState, useRef, DragEvent, ChangeEvent } from "react";
import {
  reviewManualQuestion,
  saveReviewSession,
  uploadAndExtractQuestions,
  parseQuestionsFromFile,
  type ManualReviewResponse,
} from "@/lib/api";

// ── Types ──────────────────────────────────────────────────────────────────
type QuestionType = "pg" | "essay" | "isian";

interface ParsedQuestion {
  id: string;
  text: string;
  type: QuestionType;
  originalIndex: number;
}

interface ReviewedQuestion extends ParsedQuestion {
  originalText: string;
  review?: ManualReviewResponse;
  editedText: string;
  isExpanded: boolean;
}

// ── Constants ──────────────────────────────────────────────────────────────
const ALLOWED_FILE_TYPES = [
  "application/pdf",
  "application/msword",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "application/vnd.ms-excel",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  "image/png",
  "image/jpeg",
];

const EXPORT_FORMATS = [
  { value: "docx", label: "Word (.docx)" },
  { value: "pdf", label: "PDF (.pdf)" },
  { value: "xlsx", label: "Excel (.xlsx)" },
] as const;

// ── Helper: Manual text parser (hanya untuk input manual, bukan file) ─────
function parseQuestionsFromText(rawText: string): ParsedQuestion[] {
  if (!rawText.trim()) return [];

  // Strategi 1: Pisah berdasarkan baris kosong dulu
  const blocks = rawText
    .split(/\n\s*\n/)
    .map((b) => b.trim())
    .filter((b) => b.length > 0);

  if (blocks.length > 1) {
    return blocks.map((block, i) => ({
      id: crypto.randomUUID(),
      text: block.replace(/^\d+[\.\)]\s*/, '').trim(),
      type: detectQuestionType(block),
      originalIndex: i,
    }));
  }

  // Strategi 2: Split berdasarkan nomor soal
  const lines = rawText.split('\n').map((l) => l.trim());
  const questions: ParsedQuestion[] = [];
  let buffer = '';
  let index = 0;

  for (const line of lines) {
    if (!line) continue;
    const isNumbered = /^\d+[\.\)]\s+/.test(line);
    const isPGOption = /^[a-dA-D][\.\)]\s+/.test(line);
    const isNewQuestion = isNumbered && buffer.trim() && !isPGOption;

    if (isNewQuestion) {
      questions.push({
        id: crypto.randomUUID(),
        text: buffer.trim().replace(/^\d+[\.\)]\s*/, ''),
        type: detectQuestionType(buffer),
        originalIndex: index++,
      });
      buffer = line;
    } else {
      buffer += (buffer ? '\n' : '') + line;
    }
  }

  if (buffer.trim()) {
    questions.push({
      id: crypto.randomUUID(),
      text: buffer.trim().replace(/^\d+[\.\)]\s*/, ''),
      type: detectQuestionType(buffer),
      originalIndex: index,
    });
  }

  return questions.length > 0 ? questions : [{
    id: crypto.randomUUID(),
    text: rawText.trim(),
    type: detectQuestionType(rawText),
    originalIndex: 0,
  }];
}

function detectQuestionType(text: string): QuestionType {
  const lower = text.toLowerCase();
  if (/\n?\s*[a-dA-D][\.\)]\s+\S/.test(text)) return "pg";
  if (/\bisian|lengkapi|isi titik-titik/i.test(lower)) return "isian";
  return "essay";
}

function formatFileSize(bytes: number): string {
  if (bytes === 0) return "0 Bytes";
  const k = 1024;
  const sizes = ["Bytes", "KB", "MB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}

// ── Main Component ─────────────────────────────────────────────────────────
export default function ReviewPage() {
  const { isAuthenticated } = useAuthGuard();
  const [rawInput, setRawInput] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  if (!isAuthenticated) return null;
  const [isProcessingFile, setIsProcessingFile] = useState(false);
  const [fileProcessStep, setFileProcessStep] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [parsedQuestions, setParsedQuestions] = useState<ParsedQuestion[]>([]);
  const [showPreview, setShowPreview] = useState(false);
  const [filters, setFilters] = useState<Record<QuestionType, boolean>>({
    pg: true, essay: true, isian: true,
  });

  const [reviewedQuestions, setReviewedQuestions] = useState<ReviewedQuestion[]>([]);
  const [analyzingId, setAnalyzingId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [exportFormat, setExportFormat] = useState<(typeof EXPORT_FORMATS)[number]["value"]>("docx");
  const [sessionSaved, setSessionSaved] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  // ── File Handlers ────────────────────────────────────────────────────────
  const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault(); setIsDragging(true);
  };
  const handleDragLeave = () => setIsDragging(false);

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && ALLOWED_FILE_TYPES.includes(droppedFile.type)) {
      setFile(droppedFile); setError("");
    } else {
      setError("Format file tidak didukung. Gunakan PDF, Word, Excel, PNG, atau JPG.");
    }
  };

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile && ALLOWED_FILE_TYPES.includes(selectedFile.type)) {
      setFile(selectedFile); setError("");
    } else {
      setError("Format file tidak didukung.");
    }
  };

  const removeFile = () => {
    setFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  // ── Parsing ──────────────────────────────────────────────────────────────
  const handleParse = async () => {
    if (!rawInput.trim() && !file) {
      setError("Masukkan teks soal atau upload file terlebih dahulu.");
      return;
    }
    setError("");

    // ── Alur File: Upload → Ekstrak Teks → AI Parse Soal ─────────────────
    if (file) {
      setIsProcessingFile(true);
      try {
        // Step 1: Ekstrak teks dari file via backend
        setFileProcessStep("Mengekstrak teks dari file...");
        const extractedText = await uploadAndExtractQuestions(file);

        if (!extractedText || extractedText.trim().length < 10) {
          setError("Gagal mengekstrak teks dari file. Coba paste teks soal secara manual.");
          return;
        }

        // Step 2: AI identifikasi soal dari teks ekstraksi
        // Menggunakan Qwen LLM via /questions/parse-from-file
        // Support semua format: bernomor, tidak bernomor, PG, Essay, Isian, campur
        setFileProcessStep("AI mengidentifikasi soal dari teks...");
        const parseResult = await parseQuestionsFromFile(extractedText);

        if (!parseResult.success || parseResult.questions.length === 0) {
          setError(parseResult.message || "Tidak ada soal teridentifikasi dari file.");
          return;
        }

        const parsed: ParsedQuestion[] = parseResult.questions.map((q, i) => ({
          id: crypto.randomUUID(),
          text: q.text,
          type: q.type as QuestionType,
          originalIndex: i,
        }));

        setParsedQuestions(parsed);
        setShowPreview(true);

      } catch (err) {
        setError("Gagal memproses file. Coba paste teks soal secara manual.");
      } finally {
        setIsProcessingFile(false);
        setFileProcessStep("");
      }
      return;
    }

    // ── Alur Manual Text: parse dengan regex ──────────────────────────────
    const parsed = parseQuestionsFromText(rawInput);
    if (parsed.length === 0) {
      setError("Tidak ada soal yang terdeteksi. Pastikan format teks sudah benar.");
      return;
    }
    setParsedQuestions(parsed);
    setShowPreview(true);
  };

  const handleStartReview = () => {
    const selected = parsedQuestions.filter((q) => filters[q.type]);
    if (selected.length === 0) {
      setError("Pilih minimal satu tipe soal untuk dianalisis.");
      return;
    }
    setReviewedQuestions(
      selected.map((q) => ({
        ...q,
        originalText: q.text,
        editedText: q.text,
        isExpanded: true,
      }))
    );
    setShowPreview(false);
  };

  // ── Review Logic ─────────────────────────────────────────────────────────
  const handleAnalyzeSingle = async (questionId: string) => {
    const question = reviewedQuestions.find((q) => q.id === questionId);
    if (!question) return;
    setAnalyzingId(questionId);
    setError("");
    try {
      const data = await reviewManualQuestion(question.editedText, question.type);
      setReviewedQuestions((prev) =>
        prev.map((q) => (q.id === questionId ? { ...q, review: data } : q))
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menganalisis soal.");
    } finally {
      setAnalyzingId(null);
    }
  };

  const handleApplySuggestion = (questionId: string, suggestionIndex: number) => {
    setReviewedQuestions((prev) =>
      prev.map((q) => {
        if (q.id !== questionId || !q.review) return q;
        const suggestion = q.review.revision_suggestions[suggestionIndex];
        if (!suggestion) return q;
        return { ...q, editedText: suggestion.revised_question };
      })
    );
  };

  const handleApplyAllSuggestions = () => {
    setReviewedQuestions((prev) =>
      prev.map((q) => {
        if (!q.review || q.review.revision_suggestions.length === 0) return q;
        return { ...q, editedText: q.review.revision_suggestions[0].revised_question };
      })
    );
  };

  const toggleExpand = (questionId: string) => {
    setReviewedQuestions((prev) =>
      prev.map((q) => (q.id === questionId ? { ...q, isExpanded: !q.isExpanded } : q))
    );
  };

  // ── Export ───────────────────────────────────────────────────────────────
  const handleExport = () => {
    const rows = reviewedQuestions.map((q, i) => {
      const changeLabel = q.review?.revision_suggestions?.[0]?.metrics?.change_level || "-";
      const bleu4 = q.review?.revision_suggestions?.[0]?.metrics?.bleu4?.toFixed(2) || "-";
      const rougeL = q.review?.revision_suggestions?.[0]?.metrics?.rouge_l?.toFixed(2) || "-";
      return `<tr>
        <td style="border:1px solid #ddd;padding:8px;text-align:center;">${i + 1}</td>
        <td style="border:1px solid #ddd;padding:8px;font-weight:bold;">${q.type.toUpperCase()}</td>
        <td style="border:1px solid #ddd;padding:8px;">${q.originalText}</td>
        <td style="border:1px solid #ddd;padding:8px;background:#f9fafb;">${q.editedText}</td>
        <td style="border:1px solid #ddd;padding:8px;text-align:center;">${q.review?.current_bloom_level || '-'}</td>
        <td style="border:1px solid #ddd;padding:8px;text-align:center;">${bleu4}</td>
        <td style="border:1px solid #ddd;padding:8px;text-align:center;">${rougeL}</td>
        <td style="border:1px solid #ddd;padding:8px;text-align:center;">${changeLabel}</td>
      </tr>`;
    }).join("");

    const html = `
      <html xmlns:o="urn:schemas-microsoft-com:office:office"
            xmlns:w="urn:schemas-microsoft-com:office:word"
            xmlns="http://www.w3.org/TR/REC-html40">
      <head><meta charset="utf-8"><title>Hasil Review Soal</title></head>
      <body style="font-family:Calibri,sans-serif;font-size:11pt;">
        <h2 style="color:#4f46e5;">Laporan Review Soal — EduAssist</h2>
        <p style="color:#6b7280;font-size:10pt;">Digenerate: ${new Date().toLocaleDateString("id-ID")}</p>
        <table style="border-collapse:collapse;width:100%;margin-top:16px;">
          <thead>
            <tr style="background:#f3f4f6;">
              <th style="border:1px solid #ddd;padding:8px;">No</th>
              <th style="border:1px solid #ddd;padding:8px;">Tipe</th>
              <th style="border:1px solid #ddd;padding:8px;">Soal Asli (Guru)</th>
              <th style="border:1px solid #ddd;padding:8px;">Soal Final (Revisi AI)</th>
              <th style="border:1px solid #ddd;padding:8px;">Bloom</th>
              <th style="border:1px solid #ddd;padding:8px;">BLEU-4</th>
              <th style="border:1px solid #ddd;padding:8px;">ROUGE-L</th>
              <th style="border:1px solid #ddd;padding:8px;">Perubahan</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
        <p style="margin-top:16px;font-size:9pt;color:#9ca3af;">
          BLEU-4: Papineni et al. (2002) • ROUGE-L: Lin (2004)
        </p>
      </body></html>`;

    const blob = new Blob([html], {
      type: exportFormat === "xlsx" ? "application/vnd.ms-excel" : "application/msword",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `laporan-review-soal.${exportFormat === "xlsx" ? "xls" : "doc"}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // ── Save to History ───────────────────────────────────────────────────────
  const handleSaveToHistory = async () => {
    if (isSaving || sessionSaved) return;
    setIsSaving(true);
    setError("");
    try {
      await saveReviewSession({
        questions: reviewedQuestions.map((q) => ({
          text: q.text,
          editedText: q.editedText,
          originalText: q.originalText,
          type: q.type,
          review: q.review || null,
        })),
        source_type: file ? "file" : "manual",
        file_name: file?.name,
      });
      setSessionSaved(true);
      setTimeout(() => setSessionSaved(false), 3000);
    } catch {
      setError("Gagal menyimpan ke history. Pastikan kamu sudah login.");
    } finally {
      setIsSaving(false);
    }
  };

  // ── Filter Handlers ──────────────────────────────────────────────────────
  const toggleFilter = (type: QuestionType) =>
    setFilters((prev) => ({ ...prev, [type]: !prev[type] }));

  // ── Render ────────────────────────────────────────────────────────────────
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-blue-50 pt-24 md:pt-28 pb-12">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">

        {/* Header */}
        <div className="text-center md:text-left space-y-2">
          <div className="inline-flex items-center gap-2 bg-violet-100 text-violet-700 px-3 py-1 rounded-full text-xs font-semibold mb-2">
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
            </svg>
            Automated Item Reviewer
          </div>
          <h1 className="text-3xl md:text-4xl font-bold text-gray-900 tracking-tight">Review Soal Manual</h1>
          <p className="text-gray-500 max-w-2xl">
            Paste soal atau upload file (PDF/Word/Excel). AI akan membaca teks,
            mengidentifikasi soal, menilai kualitas, dan memberikan saran revisi berbobot.
          </p>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border-l-4 border-red-500 rounded-r-xl p-4">
            <div className="flex items-start gap-3">
              <svg className="w-5 h-5 text-red-500 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <div>
                <h3 className="font-semibold text-red-800">Terjadi Kesalahan</h3>
                <p className="text-sm text-red-600 mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* STEP 1: Input */}
        {!showPreview && reviewedQuestions.length === 0 && (
          <div className="bg-white rounded-2xl shadow-xl shadow-gray-200/50 border border-gray-100 overflow-hidden">
            <div className="p-6 sm:p-8 space-y-6">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Paste Soal Anda</label>
                <textarea
                  value={rawInput}
                  onChange={(e) => setRawInput(e.target.value)}
                  placeholder={"Contoh:\n1. Apa itu fotosintesis?\n2. Jelaskan perbedaan mitosis dan meiosis!\n3. Gerakan meremas pada dinding faring dinamakan?\nA. Peristaltik\nB. Lurus\nC. Memutar\nD. Parabolik"}
                  rows={8}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-violet-500 focus:border-violet-500 outline-none transition-all resize-y text-gray-700 placeholder-gray-400 font-mono text-sm"
                />
                <p className="mt-2 text-xs text-gray-500 text-right">{rawInput.length} karakter</p>
              </div>

              <div className="flex items-center gap-4">
                <div className="flex-1 h-px bg-gray-200"></div>
                <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">atau upload file</span>
                <div className="flex-1 h-px bg-gray-200"></div>
              </div>

              <div
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`relative border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all duration-200 ${
                  isDragging ? "border-violet-500 bg-violet-50"
                  : file ? "border-emerald-300 bg-emerald-50/50"
                  : "border-gray-300 hover:border-violet-400 hover:bg-gray-50"
                }`}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.doc,.docx,.xls,.xlsx,.png,.jpg,.jpeg"
                  onChange={handleFileChange}
                  className="hidden"
                />
                {!file ? (
                  <div className="space-y-2">
                    <div className="mx-auto w-12 h-12 bg-violet-100 text-violet-600 rounded-full flex items-center justify-center mb-3">
                      <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                      </svg>
                    </div>
                    <p className="text-sm font-medium text-gray-700">
                      Drag & drop file, atau <span className="text-violet-600 underline">pilih file</span>
                    </p>
                    <p className="text-xs text-gray-500">
                      PDF, Word, Excel — teks diekstrak + AI identifikasi soal otomatis
                    </p>
                  </div>
                ) : (
                  <div className="flex items-center justify-between bg-white rounded-lg p-3 border border-gray-200 shadow-sm">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-blue-100 text-blue-600 rounded-lg flex items-center justify-center">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                      </div>
                      <div className="text-left">
                        <p className="text-sm font-medium text-gray-900 truncate max-w-[200px] sm:max-w-xs">{file.name}</p>
                        <p className="text-xs text-gray-500">{formatFileSize(file.size)}</p>
                      </div>
                    </div>
                    <button
                      onClick={(e) => { e.stopPropagation(); removeFile(); }}
                      className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-full transition"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  </div>
                )}
              </div>

              <button
                onClick={handleParse}
                disabled={isProcessingFile || (!rawInput.trim() && !file)}
                className="w-full bg-gradient-to-r from-violet-600 to-blue-600 hover:from-violet-700 hover:to-blue-700 text-white font-semibold py-3.5 px-6 rounded-xl shadow-lg shadow-violet-500/25 disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none transition-all duration-200 flex items-center justify-center gap-2"
              >
                {isProcessingFile ? (
                  <>
                    <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    <span>{fileProcessStep || "Memproses file..."}</span>
                  </>
                ) : (
                  <>
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h7" />
                    </svg>
                    <span>{file ? "Proses File dengan AI" : "Parsing & Preview Soal"}</span>
                  </>
                )}
              </button>
            </div>
          </div>
        )}

        {/* STEP 2: Preview */}
        {showPreview && (
          <div className="bg-white rounded-2xl shadow-xl shadow-gray-200/50 border border-gray-100 overflow-hidden">
            <div className="p-6 sm:p-8 space-y-6">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold text-gray-900">
                    Preview Soal ({parsedQuestions.length})
                  </h2>
                  {file && (
                    <p className="text-xs text-violet-600 mt-1">
                      Diidentifikasi oleh AI dari: {file.name}
                    </p>
                  )}
                </div>
                <button
                  onClick={() => { setShowPreview(false); setParsedQuestions([]); }}
                  className="text-sm text-gray-500 hover:text-gray-700 underline"
                >
                  ← Edit Input
                </button>
              </div>

              <div className="flex flex-wrap items-center gap-3 p-4 bg-gray-50 rounded-xl">
                <span className="text-sm font-medium text-gray-600">Filter Tipe:</span>
                {(["pg", "essay", "isian"] as QuestionType[]).map((t) => (
                  <label key={t} className="flex items-center gap-2 text-sm cursor-pointer">
                    <input
                      type="checkbox"
                      checked={filters[t]}
                      onChange={() => toggleFilter(t)}
                      className="w-4 h-4 text-violet-600 border-gray-300 rounded focus:ring-violet-500"
                    />
                    <span className="capitalize">
                      {t === "pg" ? "Pilihan Ganda" : t === "essay" ? "Essay" : "Isian"}
                    </span>
                  </label>
                ))}
                <div className="flex-1"></div>
                <button onClick={() => setFilters({ pg: true, essay: true, isian: true })} className="text-xs text-violet-600 hover:underline">Pilih Semua</button>
                <button onClick={() => setFilters({ pg: false, essay: false, isian: false })} className="text-xs text-gray-500 hover:underline">Hapus Semua</button>
              </div>

              <div className="space-y-3 max-h-96 overflow-y-auto pr-2">
                {parsedQuestions.filter((q) => filters[q.type]).map((q, idx) => (
                  <div key={q.id} className="flex items-start gap-3 p-4 bg-gray-50 rounded-xl border border-gray-100">
                    <span className="flex-shrink-0 w-6 h-6 bg-violet-100 text-violet-700 rounded-full flex items-center justify-center text-xs font-bold">{idx + 1}</span>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-gray-800 line-clamp-2 whitespace-pre-line">{q.text}</p>
                      <div className="mt-2 flex items-center gap-2">
                        <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${
                          q.type === "pg" ? "bg-blue-100 text-blue-700"
                          : q.type === "essay" ? "bg-emerald-100 text-emerald-700"
                          : "bg-amber-100 text-amber-700"
                        }`}>
                          {q.type === "pg" ? "PG" : q.type === "essay" ? "ESSAY" : "ISIAN"}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <button
                onClick={handleStartReview}
                disabled={parsedQuestions.filter((q) => filters[q.type]).length === 0}
                className="w-full bg-gradient-to-r from-violet-600 to-blue-600 hover:from-violet-700 hover:to-blue-700 text-white font-semibold py-3.5 px-6 rounded-xl shadow-lg shadow-violet-500/25 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 flex items-center justify-center gap-2"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                </svg>
                <span>Review {parsedQuestions.filter((q) => filters[q.type]).length} Soal dengan AI</span>
              </button>
            </div>
          </div>
        )}

        {/* STEP 3: Review Results */}
        {reviewedQuestions.length > 0 && (
          <div className="space-y-6">
            {/* Bulk Actions */}
            <div className="bg-white rounded-xl shadow-lg shadow-gray-200/50 border border-gray-100 p-4 flex flex-wrap items-center gap-3">
              <button onClick={handleApplyAllSuggestions} className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium rounded-lg transition flex items-center gap-2">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                Terapkan Semua Saran AI
              </button>
              <div className="flex-1"></div>
              <div className="flex items-center gap-2">
                <select
                  value={exportFormat}
                  onChange={(e) => setExportFormat(e.target.value as any)}
                  className="px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-violet-500 outline-none"
                >
                  {EXPORT_FORMATS.map((fmt) => (
                    <option key={fmt.value} value={fmt.value}>{fmt.label}</option>
                  ))}
                </select>
                <button onClick={handleExport} className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg transition flex items-center gap-2">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                  </svg>
                  Download Laporan
                </button>
              </div>
              <button
                onClick={handleSaveToHistory}
                disabled={isSaving || sessionSaved}
                className={`px-4 py-2 text-sm font-medium rounded-lg transition flex items-center gap-2 ${
                  sessionSaved ? "bg-green-100 text-green-700 cursor-default"
                  : isSaving ? "bg-gray-100 text-gray-400 cursor-not-allowed"
                  : "bg-violet-600 hover:bg-violet-700 text-white"
                }`}
              >
                {isSaving ? (
                  <><svg className="animate-spin w-4 h-4" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" /></svg>Menyimpan...</>
                ) : sessionSaved ? (
                  <><svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>Tersimpan</>
                ) : (
                  <><svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7H5a2 2 0 00-2 2v9a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-3m-4 0V5a2 2 0 114 0v2M8 7h8" /></svg>Simpan ke History</>
                )}
              </button>
            </div>

            {/* Review List */}
            <div className="space-y-4">
              {reviewedQuestions.map((q, idx) => (
                <div key={q.id} className="bg-white rounded-2xl shadow-lg shadow-gray-200/50 border border-gray-100 overflow-hidden">
                  <button onClick={() => toggleExpand(q.id)} className="w-full px-6 py-4 flex items-center justify-between bg-gray-50 hover:bg-gray-100 transition">
                    <div className="flex items-center gap-3">
                      <span className="w-8 h-8 bg-violet-100 text-violet-700 rounded-full flex items-center justify-center text-sm font-bold">{idx + 1}</span>
                      <div className="text-left">
                        <p className="font-medium text-gray-900 line-clamp-1">{q.editedText}</p>
                        <div className="flex items-center gap-2 mt-1">
                          <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${q.type === "pg" ? "bg-blue-100 text-blue-700" : q.type === "essay" ? "bg-emerald-100 text-emerald-700" : "bg-amber-100 text-amber-700"}`}>
                            {q.type === "pg" ? "PG" : q.type === "essay" ? "ESSAY" : "ISIAN"}
                          </span>
                          {q.review && <span className="text-xs text-gray-500">• {q.review.current_bloom_level}</span>}
                          {q.review && (
                            <span className={`text-xs px-1.5 py-0.5 rounded-full ${
                              (q.review.scores?.overall_quality ?? 0) >= 70 ? "bg-green-100 text-green-700"
                              : (q.review.scores?.overall_quality ?? 0) >= 50 ? "bg-amber-100 text-amber-700"
                              : "bg-red-100 text-red-700"
                            }`}>
                              {(q.review.scores?.overall_quality ?? 0) >= 70 ? "LAYAK"
                               : (q.review.scores?.overall_quality ?? 0) >= 50 ? "REVISI"
                               : "TIDAK LAYAK"}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                    <svg className={`w-5 h-5 text-gray-400 transition-transform ${q.isExpanded ? "rotate-180" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                    </svg>
                  </button>

                  {q.isExpanded && (
                    <div className="p-6 space-y-4 border-t border-gray-100">
                      <div>
                        <label className="block text-sm font-semibold text-gray-700 mb-2">Soal (Editable)</label>
                        <textarea
                          value={q.editedText}
                          onChange={(e) => setReviewedQuestions((prev) =>
                            prev.map((item) => item.id === q.id ? { ...item, editedText: e.target.value } : item)
                          )}
                          rows={4}
                          className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-violet-500 focus:border-violet-500 outline-none transition-all resize-y text-gray-700 font-mono text-sm"
                        />
                      </div>

                      {!q.review && (
                        <button
                          onClick={() => handleAnalyzeSingle(q.id)}
                          disabled={analyzingId === q.id}
                          className="w-full sm:w-auto px-4 py-2 bg-violet-600 hover:bg-violet-700 text-white text-sm font-medium rounded-lg transition flex items-center justify-center gap-2 disabled:opacity-50"
                        >
                          {analyzingId === q.id ? (
                            <><svg className="animate-spin h-4 w-4" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" /></svg>Menganalisis...</>
                          ) : (
                            <><svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>Analisis Soal Ini</>
                          )}
                        </button>
                      )}

                      {q.review && (
                        <div className="space-y-4">
                          {/* Skor */}
                          <div className="bg-slate-50 border border-gray-200 rounded-xl p-4">
                            <h4 className="text-sm font-semibold text-gray-800 mb-3">Skor Evaluasi</h4>
                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                              {[
                                { label: "Overall", value: q.review.scores?.overall_quality, color: "text-violet-600" },
                                { label: "Bloom Align", value: q.review.scores?.bloom_alignment, color: "text-blue-600" },
                                { label: "Clarity", value: q.review.scores?.linguistic_clarity, color: "text-emerald-600" },
                              ].map(({ label, value, color }) => (
                                <div key={label} className="bg-white p-3 rounded-lg border border-gray-100 text-center">
                                  <span className="text-xs text-gray-500">{label}</span>
                                  <p className={`text-lg font-bold ${color}`}>{value ?? "-"}%</p>
                                </div>
                              ))}
                              <div className="bg-white p-3 rounded-lg border border-gray-100 text-center">
                                <span className="text-xs text-gray-500">Keyakinan AI</span>
                                <p className="text-lg font-bold text-gray-700">{(q.review.confidence_score * 100).toFixed(0)}%</p>
                              </div>
                            </div>
                          </div>

                          {/* Bloom & Bobot */}
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                            <div className="bg-gradient-to-br from-violet-500 to-purple-600 rounded-xl p-4 text-white">
                              <span className="text-xs opacity-90">Level Bloom Terdeteksi</span>
                              <p className="text-xl font-bold">{q.review.current_bloom_level}</p>
                            </div>
                            <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
                              <span className="text-xs text-gray-500">Bobot Kognitif</span>
                              <p className="text-sm font-medium text-gray-800 mt-1">{q.review.cognitive_weight_assessment}</p>
                            </div>
                          </div>

                          {/* Temuan */}
                          {q.review.quality_issues.length > 0 && (
                            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
                              <h4 className="font-semibold text-amber-900 mb-2 text-sm">Temuan Masalah</h4>
                              <ul className="space-y-1">
                                {q.review.quality_issues.map((issue, i) => (
                                  <li key={i} className="text-sm text-amber-800 flex items-start gap-2">
                                    <span className="w-1.5 h-1.5 bg-amber-500 rounded-full mt-1.5 flex-shrink-0" />
                                    {issue}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* Saran + BLEU-4 & ROUGE-L */}
                          {q.review.revision_suggestions.length > 0 && (
                            <div className="space-y-3">
                              <h4 className="font-semibold text-gray-900 text-sm">Saran Perbaikan AI + Metrik Perubahan</h4>
                              {q.review.revision_suggestions.map((sug, sIdx) => (
                                <div key={sIdx} className={`rounded-xl border-l-4 p-4 ${sug.severity === "major" ? "bg-red-50 border-red-500" : "bg-emerald-50 border-emerald-500"}`}>
                                  <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                                    <div className="flex items-center gap-2">
                                      <span className={`px-2 py-0.5 text-xs font-bold rounded-full ${sug.severity === "major" ? "bg-red-200 text-red-800" : "bg-emerald-200 text-emerald-800"}`}>
                                        {sug.severity === "major" ? "Urgen" : "Minor"}
                                      </span>
                                      <span className="text-xs text-gray-600">Target: {sug.new_bloom_level}</span>
                                    </div>
                                    {sug.metrics && (
                                      <div className="flex items-center gap-2 text-xs text-gray-500 bg-white/70 px-2 py-1 rounded-md">
                                        <span>BLEU-4: {sug.metrics.bleu4.toFixed(2)}</span>
                                        <span>•</span>
                                        <span>ROUGE-L: {sug.metrics.rouge_l.toFixed(2)}</span>
                                        <span className={`px-1.5 py-0.5 rounded font-medium ${
                                          sug.metrics.change_level === "major" ? "bg-red-100 text-red-700"
                                          : sug.metrics.change_level === "moderate" ? "bg-amber-100 text-amber-700"
                                          : "bg-green-100 text-green-700"
                                        }`}>
                                          {sug.metrics.change_level === "major" ? "Besar"
                                           : sug.metrics.change_level === "moderate" ? "Sedang"
                                           : "Kecil"}
                                        </span>
                                      </div>
                                    )}
                                  </div>
                                  <p className="text-sm text-gray-700 mb-2">{sug.instruction}</p>
                                  <div className="bg-white rounded-lg p-3 border border-gray-200 mb-3">
                                    <p className="text-xs font-medium text-gray-500 mb-1">Hasil Revisi AI:</p>
                                    <p className="text-sm text-gray-800 italic">"{sug.revised_question}"</p>
                                  </div>
                                  <div className="flex items-center justify-between">
                                    <p className="text-xs text-gray-500 italic">"{sug.pedagogical_rationale}"</p>
                                    <button
                                      onClick={() => handleApplySuggestion(q.id, sIdx)}
                                      className="text-xs font-medium text-violet-600 hover:text-violet-700 underline flex items-center gap-1 ml-2"
                                    >
                                      <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                                      </svg>
                                      Terapkan
                                    </button>
                                  </div>
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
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