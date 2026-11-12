# backend/app/services/ai/prompts.py
import random
from typing import List, Optional
from ...utils.constants import BLOOM_LEVELS, EDUCATION_LEVELS

# ── Mapping bahasa per subject_code ──────────────────────────────────────────
# Format: 'subject_code': 'language_code'
SUBJECT_LANGUAGE = {
    # Bahasa Inggris → soal dalam English
    'bahasa_inggris_sd': 'en',
    'bahasa_inggris_smp': 'en',
    'bahasa_inggris_sma': 'en',
    'bahasa_inggris_smk': 'en',
    'bahasa_inggris_mi': 'en',
    'bahasa_inggris_mts': 'en',
    'bahasa_inggris_ma': 'en',
    'bahasa_inggris_mak': 'en',
    'bahasa_inggris_paket_b': 'en',
    'bahasa_inggris_paket_c': 'en',
    'bahasa_inggris_smpit': 'en',
    'bahasa_inggris_smait': 'en',
    'bahasa_sastra_inggris_sma': 'en',
    # Bahasa Arab → soal dalam Arabic
    'bahasa_arab_mi': 'ar',
    'bahasa_arab_mts': 'ar',
    'bahasa_arab_ma': 'ar',
    'bahasa_arab_mak': 'ar',
    'bahasa_arab_smp': 'ar',
    'bahasa_arab_sma': 'ar',
    'bahasa_arab_smpit': 'ar',
    'bahasa_arab_smait': 'ar',
    # Bahasa Jerman → soal dalam German
    'bahasa_jerman_sma': 'de',
    # Bahasa Perancis → soal dalam French
    'bahasa_perancis_sma': 'fr',
    # Bahasa Jepang → soal dalam Japanese
    'bahasa_jepang_sma': 'ja',
    # Bahasa Mandarin → soal dalam Chinese
    'bahasa_mandarin_sma': 'zh',
    # Bahasa Daerah → tetap Indonesia (soal tentang bahasa daerah, bukan dalam bahasa daerah)
    'bahasa_daerah_sd': 'id',
    'bahasa_daerah_smp': 'id',
    'bahasa_daerah_mi': 'id',
    'bahasa_daerah_mts': 'id',
}

# ── Instruksi bahasa per language_code ───────────────────────────────────────
LANGUAGE_CONFIG = {
    'id': {
        'instruction': 'Gunakan Bahasa Indonesia yang baku sesuai PUEBI, jelas, dan sesuai usia kelas {grade}.',
        'anchor_instruction': (
            'Soal terinspirasi dari konsep atau fakta dalam teks — kembangkan dengan kalimat yang natural dan tidak kaku.'
        ),
        'example_bad': '"Jelaskan proses fotosintesis!"  terlalu umum, bisa dijawab tanpa baca teks',
        'example_good': (
            'Variasi gaya soal yang baik (pilih sesuai level):\n'
            '  a) Pertanyaan langsung  : "Mengapa klorofil berperan penting dalam reaksi terang fotosintesis?"\n'
            '  b) Skenario             : "Jika kamu seorang ilmuwan yang meneliti fotosintesis, bagaimana kamu akan'
            ' menjelaskan fungsi klorofil kepada siswa SD?"\n'
            '  c) Berbasis masalah     : "Tanaman di ruang gelap tidak tumbuh dengan baik. Kaitkan dengan peran klorofil!"\n'
            '  d) Reflektif            : "Menurutmu, apa jadinya jika daun tidak memiliki klorofil?"\n'
            '  e) Perbandingan         : "Apa perbedaan peran klorofil dan aksesori pigmen dalam fotosintesis?"\n'
            'Gaya-gaya ini membuat soal terasa natural dan tidak kaku.'
        ),
        'output_note': 'Tulis soal dalam Bahasa Indonesia.',
        'previous_label': 'SOAL YANG SUDAH DIBUAT (JANGAN DUPLIKAT ATAU MIRIP TOPIKNYA)',
        'previous_note': '→ Soal baru WAJIB menguji konsep atau fakta BERBEDA yang belum disentuh soal-soal di atas.',
    },

   'en': {
        'instruction': 'Write the question in clear academic English appropriate for grade {grade} students. Follow standard English grammar.',
        'anchor_instruction': (
            'The question must test a concept, fact, or event that can only be answered after reading the text. '
            'You may use terms from the text, but rephrase naturally. '
            'Avoid overusing phrases like "Based on the text…", "According to the text…". Let the question implicitly require the text.'
        ),
        'example_bad': '"Explain photosynthesis!" ← too generic, can be answered without reading the text',
        'example_good': (
            'Variety of good question styles (choose according to level):\n'
            '  a) Direct: "Why is chlorophyll crucial in the light reaction of photosynthesis?"\n'
            '  b) Scenario: "If you were a scientist explaining chlorophyll to elementary students, how would you describe its function?"\n'
            '  c) Problem-based: "A plant in a dark room grows poorly. Relate this to the role of chlorophyll!"\n'
            '  d) Reflective: "What do you think would happen if leaves had no chlorophyll?"\n'
            '  e) Comparison: "What is the difference between chlorophyll and accessory pigments in photosynthesis?"'
        ),
        'output_note': 'Write the question in English only.',
        'previous_label': 'QUESTIONS ALREADY CREATED (DO NOT DUPLICATE OR USE SIMILAR TOPICS)',
        'previous_note': '→ The new question MUST test a DIFFERENT concept or fact not yet covered by the questions above.',
    },
    
    'ar': {
        'instruction': 'اكتب السؤال باللغة العربية الفصحى المناسبة لمستوى الطالب في الصف {grade}.',
        'anchor_instruction': (
            'إلزامي: يجب أن يذكر السؤال صراحةً على الأقل واحداً من: '
            'اسم شخص، مصطلح تقني، رقم/بيانات، اسم حدث، أو اسم مفهوم '
            'موجود بالضبط في النص أعلاه.'
        ),
        'example_bad': '"اشرح عملية التمثيل الضوئي!" ← عام جداً',
        'example_good': '"بناءً على النص أعلاه، اشرح سبب أهمية الكلوروفيل في التفاعل الضوئي للتمثيل الضوئي!"',
        'output_note': 'اكتب السؤال باللغة العربية فقط.',
        'previous_label': 'الأسئلة التي تم إنشاؤها مسبقاً (لا تكرر أو تستخدم موضوعات مماثلة)',
        'previous_note': '→ يجب أن يختبر السؤال الجديد مفهوماً أو حقيقة مختلفة لم تُغطَّ بعد.',
    },
    'de': {
        'instruction': 'Schreiben Sie die Frage auf klarem akademischem Deutsch, das für Schüler der Klasse {grade} geeignet ist.',
        'anchor_instruction': (
            'PFLICHT: Die Frage MUSS explizit mindestens EINES nennen: '
            'einen Personennamen, Fachbegriff, Zahl/Daten, Ereignisnamen oder Konzeptnamen, '
            'der GENAU im obigen Text vorkommt.'
        ),
        'example_bad': '"Erklären Sie die Photosynthese!" ← zu allgemein',
        'example_good': '"Erklären Sie anhand des obigen Textes, warum Chlorophyll eine wichtige Rolle in der Lichtreaktion der Photosynthese spielt!"',
        'output_note': 'Schreiben Sie die Frage nur auf Deutsch.',
        'previous_label': 'BEREITS ERSTELLTE FRAGEN (NICHT DUPLIZIEREN)',
        'previous_note': '→ Die neue Frage MUSS ein anderes Konzept testen, das noch nicht behandelt wurde.',
    },
    'fr': {
        'instruction': 'Rédigez la question en français académique clair, adapté aux élèves de la classe {grade}.',
        'anchor_instruction': (
            'OBLIGATOIRE: La question DOIT mentionner explicitement au moins UN: '
            'nom de personne, terme technique, chiffre/données, nom d\'événement, ou nom de concept '
            'qui apparaît EXACTEMENT dans le texte ci-dessus.'
        ),
        'example_bad': '"Expliquez la photosynthèse!" ← trop générique',
        'example_good': '"D\'après le texte ci-dessus, expliquez pourquoi la chlorophylle joue un rôle crucial dans la réaction lumineuse de la photosynthèse!"',
        'output_note': 'Rédigez la question en français uniquement.',
        'previous_label': 'QUESTIONS DÉJÀ CRÉÉES (NE PAS DUPLIQUER)',
        'previous_note': '→ La nouvelle question DOIT tester un concept différent non encore abordé.',
    },
    'ja': {
        'instruction': '{grade}年生の生徒に適した、明確な学術的日本語で問題を書いてください。',
        'anchor_instruction': (
            '必須: 問題は上記テキストに EXACTLY 存在する人名、専門用語、数値/データ、'
            '出来事名、または概念名のうち少なくとも一つを明示的に言及しなければなりません。'
        ),
        'example_bad': '"光合成を説明しなさい！" ← 一般的すぎる',
        'example_good': '"上記のテキストに基づいて、葉緑素が光合成の光反応においてなぜ重要な役割を果たすのかを説明しなさい！"',
        'output_note': '日本語のみで問題を書いてください。',
        'previous_label': '既に作成された問題（重複や類似トピックは禁止）',
        'previous_note': '→ 新しい問題は、上記の問題でまだカバーされていない異なる概念をテストする必要があります。',
    },
    'zh': {
        'instruction': '用适合{grade}年级学生的清晰学术中文写问题。',
        'anchor_instruction': (
            '必须: 问题必须明确提及上述文本中EXACTLY出现的至少一个: '
            '人名、专业术语、数字/数据、事件名称或概念名称。'
        ),
        'example_bad': '"解释光合作用！" ← 太笼统',
        'example_good': '"根据上面的文章，解释为什么叶绿素在光合作用的光反应中起着重要作用！"',
        'output_note': '只用中文写问题。',
        'previous_label': '已创建的问题（不要重复或使用类似主题）',
        'previous_note': '→ 新问题必须测试尚未涵盖的不同概念或事实。',
    },
}

# ── Bloom verbs per bahasa ────────────────────────────────────────────────────
BLOOM_VERBS_DETAIL = {
    'id': {
        'C1': {
            'verbs': [
                'Sebutkan', 'Tuliskan', 'Identifikasikan', 'Definisikan', 'Daftarkan',
                'mengutip', 'menyebutkan', 'menjelaskan', 'menggambar', 'membilang',
                'mengidentifikasi', 'mendaftar', 'menunjukkan', 'memberi label',
                'memberi indeks', 'memasangkan', 'menamai', 'menandai', 'membaca',
                'menyadari', 'menghafal', 'meniru', 'mencatat', 'mengulang',
                'mereproduksi', 'meninjau', 'menyeleksi', 'menyatakan', 'mempelajari',
                'mentabulasi', 'memberi kode', 'menelusuri', 'menulis', 'melafalkan',
                'menjodohkan', 'menggarisbawahi', 'mengingat', 'mengenali',
                'menentukan', 'merekam', 'menyimpan', 'mengamati', 'mengetahui',
                'menginventarisasi', 'mengoleksi', 'menyusun daftar',
                'menyebut ulang', 'mengulang kembali',
                'melabel', 'mencocokkan', 'menyebutkan kembali', 'menghapal',
                'melacak', 'menandai', 'mengumpulkan', 'menerbitkan',
                'mengklasifikasikan', 'mengelompokkan', 'menyortir', 'mengurutkan',
            ],
            'ciri': 'Soal meminta siswa mengingat fakta, nama, istilah, atau definisi langsung dari teks.',
        },
        'C2': {
            'verbs': [
                'Jelaskan', 'Uraikan', 'Parafrasakan', 'Rangkumlah', 'Deskripsikan',
                'menjelaskan', 'mengartikan', 'menginterpretasikan', 'menceritakan',
                'menampilkan', 'mencontohkan', 'merangkum', 'menyimpulkan',
                'membandingkan', 'mengklasifikasikan', 'menunjukkan', 'menguraikan',
                'membedakan', 'menyadur', 'meramalkan', 'memperkirakan',
                'menerangkan', 'menggantikan', 'menarik kesimpulan', 'mempolakan',
                'memperluas', 'mengemukakan', 'menggali', 'menghubungkan',
                'mengasosiasikan', 'mengubah', 'mengonversi', 'menggeneralisasi',
                'mengilustrasikan', 'memparafrase', 'menafsirkan',
                'menguraikan makna', 'menjabarkan', 'menyatakan kembali',
                'mengaitkan', 'merinci', 'mengorganisasikan ide', 'mengklarifikasi',
                'menentukan makna', 'menjelaskan hubungan',
                'mendiskusikan', 'melakukan inferensi', 'melaporkan',
                'membeberkan', 'mempertahankan', 'memprediksi', 'mengabstraksikan',
                'mengkorelasikan', 'mengkategorikan', 'menghitung',
            ],
            'ciri': 'Soal meminta siswa menjelaskan makna, hubungan sebab-akibat, atau merangkum isi teks.',
        },
        'C3': {
            'verbs': [
                'Terapkan', 'Gunakan', 'Demonstrasikan', 'Hitung', 'Selesaikan',
                'menerapkan', 'menggunakan', 'mengoperasikan', 'melaksanakan',
                'menjalankan', 'mendemonstrasikan', 'menghitung', 'mengolah',
                'memodifikasi', 'membangun', 'mengembangkan', 'menghasilkan',
                'menyelesaikan', 'mempraktikkan', 'menyusun', 'mengimplementasikan',
                'menentukan', 'mengklasifikasi', 'menyesuaikan', 'memproses',
                'mensimulasikan', 'melakukan eksperimen', 'mengurutkan',
                'mengadaptasi', 'menggunakan rumus', 'menggunakan metode',
                'menjalankan prosedur', 'melakukan percobaan', 'menguji coba',
                'menggunakan konsep', 'memodelkan', 'mengoperasionalkan',
                'mengeksekusi', 'menerjemahkan prosedur',
                'melatih', 'membiasakan', 'mempersoalkan', 'mencegah',
                'menggambarkan', 'melakukan', 'memproduksi', 'menyelidiki',
            ],
            'ciri': 'Soal meminta siswa menggunakan konsep/prosedur dari teks dalam situasi konkret.',
        },
        'C4': {
            'verbs': [
                'Analisis', 'Bandingkan', 'Bedakan', 'Klasifikasikan', 'Telaah',
                'menganalisis', 'membedakan', 'mengkategorikan', 'mengklasifikasikan',
                'membandingkan', 'mengontraskan', 'menghubungkan', 'mengaitkan',
                'menelaah', 'menemukan pola', 'memetakan', 'mendiagnosis',
                'mendeteksi', 'menyelidiki', 'menelaah asumsi', 'mengoreksi',
                'memecah bagian', 'menyusun struktur', 'menelaah sebab akibat',
                'mengkaji', 'mengeksplorasi', 'mengorganisasi', 'menganalisis data',
                'memeriksa hubungan', 'mengidentifikasi pola', 'menganalisis argumen',
                'mengevaluasi hubungan', 'membedah konsep', 'menguraikan struktur',
                'mengkorelasikan', 'menelusuri sebab', 'menginterpretasi hubungan',
                'mengidentifikasi bias', 'menghubungkan variabel',
                'mendiagramkan', 'membagankan', 'menyeleksi', 'merinci',
                'mengedit', 'memilah', 'menegaskan', 'mentransfer',
            ],
            'ciri': 'Soal meminta siswa memecah informasi, menemukan pola, atau membandingkan komponen dari teks.',
        },
        'C5': {
            'verbs': [
                'Evaluasi', 'Nilai', 'Kritisi', 'Rekomendasikan', 'Justifikasi',
                'menilai', 'mengevaluasi', 'mengkritik', 'mempertimbangkan',
                'menimbang', 'membandingkan nilai', 'menentukan prioritas',
                'memilih alternatif', 'membuktikan', 'membela', 'mendukung',
                'membantah', 'menguji', 'menentukan keputusan', 'memvalidasi',
                'menjustifikasi', 'merekomendasikan', 'menilai efektivitas',
                'menilai kualitas', 'menguji kebenaran', 'menentukan kriteria',
                'mengukur dampak', 'memverifikasi', 'mengaudit', 'menilai kelayakan',
                'menilai relevansi', 'mengkritisi', 'menilai akurasi',
                'menentukan standar', 'menimbang bukti', 'menguji hipotesis',
                'menilai konsekuensi', 'membandingkan efektivitas',
                'menyimpulkan', 'memprediksi', 'menafsirkan', 'mempertahankan',
                'mengetes', 'memproyeksikan', 'mengarahkan', 'mengukur',
            ],
            'ciri': 'Soal meminta siswa menilai atau mempertahankan posisi berdasarkan bukti dari teks.',
        },
        'C6': {
            'verbs': [
                'Rancang', 'Buat', 'Kembangkan', 'Susun', 'Ciptakan',
                'menciptakan', 'merancang', 'menyusun', 'membuat', 'mengembangkan',
                'mendesain', 'mengkonstruksi', 'merumuskan', 'menggabungkan',
                'mengintegrasikan', 'mensintesis', 'memodifikasi', 'mentransformasi',
                'menghasilkan ide', 'menyarankan', 'menyusun rencana', 'mengorganisasi',
                'menciptakan model', 'mengembangkan konsep', 'menciptakan solusi',
                'membangun sistem', 'menyusun strategi', 'mengembangkan produk',
                'merancang program', 'menyusun proposal', 'membuat prototipe',
                'mengombinasikan', 'merekonstruksi', 'menginisiasi',
                'merancang kebijakan', 'menciptakan inovasi', 'mengembangkan metode',
                'mendesain sistem', 'merumuskan hipotesis', 'menghasilkan karya',
                'membuat desain baru',
                'mengabstraksi', 'menganimasi', 'mengkreasikan', 'merencanakan',
                'membentuk', 'memperjelas', 'mengatur', 'memperbaiki',
                'membangun', 'memperbaiki',
            ],
            'ciri': 'Soal meminta siswa menghasilkan sesuatu yang baru berdasarkan konsep dalam teks.',
        },
    },

    'en': {
        'C1': {'verbs': ['List','Identify','Define','Name','Recall'],
               'ciri': 'The question asks students to recall facts, terms, or definitions directly from the text.'},
        'C2': {'verbs': ['Explain','Describe','Summarize','Paraphrase','Interpret'],
               'ciri': 'The question asks students to explain meaning, cause-effect, or summarize the text in their own words.'},
        'C3': {'verbs': ['Apply','Use','Demonstrate','Calculate','Solve'],
               'ciri': 'The question asks students to use concepts or procedures from the text in a concrete situation.'},
        'C4': {'verbs': ['Analyze','Compare','Differentiate','Classify','Examine'],
               'ciri': 'The question asks students to break down information, find patterns, or compare components from the text.'},
        'C5': {'verbs': ['Evaluate','Assess','Critique','Recommend','Justify'],
               'ciri': 'The question asks students to judge, argue a position, or defend a stance based on evidence from the text.'},
        'C6': {'verbs': ['Design','Create','Develop','Construct','Propose'],
               'ciri': 'The question asks students to produce something new — a plan, solution, or work — based on concepts in the text.'},
    },
    'ar': {
        'C1': {'verbs': ['اذكر','حدد','عرّف','سمّي','أدرج'],
               'ciri': 'يطلب السؤال من الطالب تذكر الحقائق أو المصطلحات من النص.'},
        'C2': {'verbs': ['اشرح','صف','لخّص','وضّح','فسّر'],
               'ciri': 'يطلب السؤال من الطالب شرح المعنى أو العلاقات السببية من النص.'},
        'C3': {'verbs': ['طبّق','استخدم','أوضح','احسب','حلّ'],
               'ciri': 'يطلب السؤال من الطالب تطبيق المفاهيم في موقف ملموس.'},
        'C4': {'verbs': ['حلّل','قارن','فرّق','صنّف','افحص'],
               'ciri': 'يطلب السؤال من الطالب تحليل المعلومات أو المقارنة بين المكونات.'},
        'C5': {'verbs': ['قيّم','احكم','انتقد','أوصِ','برّر'],
               'ciri': 'يطلب السؤال من الطالب تقييم أو الدفاع عن موقف بناءً على أدلة.'},
        'C6': {'verbs': ['صمّم','أنشئ','طوّر','ابتكر','اقترح'],
               'ciri': 'يطلب السؤال من الطالب إنتاج شيء جديد بناءً على مفاهيم النص.'},
    },
    'de': {
        'C1': {'verbs': ['Nennen Sie','Identifizieren Sie','Definieren Sie','Listen Sie auf','Erinnern Sie sich an'],
               'ciri': 'Die Frage bittet Schüler, Fakten oder Definitionen direkt aus dem Text abzurufen.'},
        'C2': {'verbs': ['Erklären Sie','Beschreiben Sie','Fassen Sie zusammen','Interpretieren Sie','Paraphrasieren Sie'],
               'ciri': 'Die Frage bittet Schüler, Bedeutungen oder Ursache-Wirkung-Beziehungen zu erklären.'},
        'C3': {'verbs': ['Wenden Sie an','Verwenden Sie','Demonstrieren Sie','Berechnen Sie','Lösen Sie'],
               'ciri': 'Die Frage bittet Schüler, Konzepte in einer konkreten Situation anzuwenden.'},
        'C4': {'verbs': ['Analysieren Sie','Vergleichen Sie','Unterscheiden Sie','Klassifizieren Sie','Untersuchen Sie'],
               'ciri': 'Die Frage bittet Schüler, Informationen zu analysieren oder Komponenten zu vergleichen.'},
        'C5': {'verbs': ['Bewerten Sie','Beurteilen Sie','Kritisieren Sie','Empfehlen Sie','Begründen Sie'],
               'ciri': 'Die Frage bittet Schüler, eine Position zu bewerten oder zu verteidigen.'},
        'C6': {'verbs': ['Entwerfen Sie','Erstellen Sie','Entwickeln Sie','Konstruieren Sie','Schlagen Sie vor'],
               'ciri': 'Die Frage bittet Schüler, etwas Neues basierend auf Konzepten aus dem Text zu erstellen.'},
    },
    'fr': {
        'C1': {'verbs': ['Listez','Identifiez','Définissez','Nommez','Rappelez'],
               'ciri': 'La question demande aux élèves de se rappeler des faits ou définitions du texte.'},
        'C2': {'verbs': ['Expliquez','Décrivez','Résumez','Interprétez','Paraphrasez'],
               'ciri': 'La question demande aux élèves d\'expliquer le sens ou les relations cause-effet.'},
        'C3': {'verbs': ['Appliquez','Utilisez','Démontrez','Calculez','Résolvez'],
               'ciri': 'La question demande aux élèves d\'appliquer des concepts dans une situation concrète.'},
        'C4': {'verbs': ['Analysez','Comparez','Différenciez','Classifiez','Examinez'],
               'ciri': 'La question demande aux élèves d\'analyser des informations ou de comparer des composants.'},
        'C5': {'verbs': ['Évaluez','Jugez','Critiquez','Recommandez','Justifiez'],
               'ciri': 'La question demande aux élèves d\'évaluer ou défendre une position.'},
        'C6': {'verbs': ['Concevez','Créez','Développez','Construisez','Proposez'],
               'ciri': 'La question demande aux élèves de produire quelque chose de nouveau.'},
    },
    'ja': {
        'C1': {'verbs': ['列挙しなさい','識別しなさい','定義しなさい','名前を挙げなさい','思い出しなさい'],
               'ciri': '問題は、テキストから事実や定義を直接思い出すことを求めます。'},
        'C2': {'verbs': ['説明しなさい','描写しなさい','要約しなさい','解釈しなさい','言い換えなさい'],
               'ciri': '問題は、意味や因果関係を説明することを求めます。'},
        'C3': {'verbs': ['適用しなさい','使用しなさい','実演しなさい','計算しなさい','解決しなさい'],
               'ciri': '問題は、具体的な状況で概念を適用することを求めます。'},
        'C4': {'verbs': ['分析しなさい','比較しなさい','区別しなさい','分類しなさい','調べなさい'],
               'ciri': '問題は、情報を分析したり要素を比較することを求めます。'},
        'C5': {'verbs': ['評価しなさい','判断しなさい','批評しなさい','推薦しなさい','正当化しなさい'],
               'ciri': '問題は、証拠に基づいて立場を評価または擁護することを求めます。'},
        'C6': {'verbs': ['設計しなさい','作成しなさい','開発しなさい','構築しなさい','提案しなさい'],
               'ciri': '問題は、テキストの概念に基づいて新しいものを作ることを求めます。'},
    },
    'zh': {
        'C1': {'verbs': ['列出','识别','定义','命名','回忆'],
               'ciri': '问题要求学生直接从文本中回忆事实或定义。'},
        'C2': {'verbs': ['解释','描述','总结','解读','改写'],
               'ciri': '问题要求学生解释意义或因果关系。'},
        'C3': {'verbs': ['应用','使用','演示','计算','解决'],
               'ciri': '问题要求学生在具体情境中应用概念。'},
        'C4': {'verbs': ['分析','比较','区分','分类','检验'],
               'ciri': '问题要求学生分析信息或比较组成部分。'},
        'C5': {'verbs': ['评估','判断','批评','推荐','论证'],
               'ciri': '问题要求学生根据证据评估或捍卫立场。'},
        'C6': {'verbs': ['设计','创建','开发','构建','提出'],
               'ciri': '问题要求学生根据文本概念创造新事物。'},
    },
}


def get_language(subject_code: str) -> str:
    """Ambil kode bahasa berdasarkan subject_code. Default: 'id'"""
    return SUBJECT_LANGUAGE.get(subject_code, 'id')


def get_bloom_verbs(bloom_level: str, lang: str) -> dict:
    """Ambil verbs dan ciri soal sesuai bahasa dan level Bloom."""
    lang_verbs = BLOOM_VERBS_DETAIL.get(lang, BLOOM_VERBS_DETAIL['id'])
    return lang_verbs.get(bloom_level, {'verbs': ['Jelaskan'], 'ciri': ''})


def _extract_key_terms(material_content: str, max_terms: int = 8) -> str:
    """
    Ekstrak kata kunci penting dari teks materi untuk di-inject ke prompt
    sebagai pengingat eksplisit agar AI benar-benar menggunakan isi teks.
    Ambil kata unik yang panjangnya > 4 karakter, skip stopword umum.
    """
    stopwords = {
        'yang', 'dengan', 'untuk', 'dalam', 'pada', 'adalah', 'dari', 'ini',
        'itu', 'atau', 'dan', 'juga', 'akan', 'telah', 'sudah', 'tidak',
        'dapat', 'oleh', 'serta', 'seperti', 'tersebut', 'secara', 'lebih',
        'the', 'and', 'for', 'that', 'with', 'this', 'from', 'are', 'was',
        'have', 'been', 'they', 'their', 'will', 'also', 'into', 'which',
    }
    words = material_content.split()
    seen = set()
    terms = []
    for w in words:
        clean = w.strip('.,;:!?()"\'').lower()
        if (
            len(clean) > 4
            and clean not in stopwords
            and clean not in seen
            and clean.isalpha()
        ):
            seen.add(clean)
            terms.append(w.strip('.,;:!?()"\''))
        if len(terms) >= max_terms:
            break
    return ', '.join(terms) if terms else ''

# (a) Deteksi bahasa otomatis berdasarkan mapel
# (b) Ambil daftar kata kerja operasional sesuai level Bloom dan bahasa
# (c) Ekstrak kata kunci penting dari materi untuk di-inject ke prompt
# (d) Susun prompt final dengan f-string
def create_question_prompt(
    subject_code: str,
    subject_name: str,
    bloom_level: str,
    level: str,
    grade: int,
    material_content: str,
    question_number: int = 1,
    total_questions: int = 1,
    previous_questions: Optional[List[str]] = None
) -> str:

    # Deteksi bahasa otomatis dari subject_code
    lang = get_language(subject_code)
    lang_cfg = LANGUAGE_CONFIG.get(lang, LANGUAGE_CONFIG['id'])

    bloom_data   = BLOOM_LEVELS.get(bloom_level, {})
    bloom_label  = bloom_data.get('label', bloom_level)
    bloom_detail = get_bloom_verbs(bloom_level, lang)
    verb_list    = bloom_detail.get('verbs', ['Jelaskan'])
    forced_verb  = random.choice(verb_list)
    bloom_ciri   = bloom_detail.get('ciri', '')
    level_label  = EDUCATION_LEVELS.get(level, {}).get('label', level)

    materi_excerpt = material_content.strip() if material_content else ""

    # ── Ekstrak kata kunci dari materi sebagai anchor eksplisit (diperhalus) ──
    key_terms = _extract_key_terms(materi_excerpt, max_terms=8)
    anchor_block = ""
    if key_terms:
        anchor_block = f"""
TOPIK MATERI (sebagai referensi konteks): {key_terms}
{lang_cfg['anchor_instruction']}
"""

    # Anti-duplikat — label disesuaikan bahasa
    previous_context = ""
    if previous_questions:
        prev_list = "\n".join([f"  - {q}" for q in previous_questions[-5:]])
        previous_context = f"""
{lang_cfg['previous_label']}:
{prev_list}

{lang_cfg['previous_note']}
"""

    lang_instruction = lang_cfg['instruction'].format(grade=grade)
    example_bad  = lang_cfg['example_bad']
    example_good = lang_cfg['example_good']
    output_note  = lang_cfg['output_note']

    # Proses berpikir multi-level (sudah ada)
    proses_berpikir = f"""Proses berpikir sebelum menulis — sesuaikan dengan level {bloom_level}:

Jika level C1 (Mengingat):
1. Pilih satu fakta/data/nama yang spesifik dari teks.
2. Rumuskan pertanyaan yang meminta siswa menyebutkan ulang fakta itu — misalnya dengan kata tanya “Apa”, “Siapa”, “Kapan”, “Berapa”.
3. Pastikan jawaban hanya bisa ditemukan di teks, bukan dari ingatan umum.
4. Cek: apakah soal ini benar-benar C1? Jika sudah, tulis.

Jika level C2 (Memahami):
1. Pilih satu konsep atau hubungan sebab-akibat yang ada di teks.
2. Rumuskan pertanyaan yang meminta siswa menjelaskan makna, meringkas, atau mencontohkan — misalnya “Mengapa”, “Bagaimana”, “Apa maksudnya”.
3. Pastikan siswa harus menunjukkan pemahaman (bukan sekadar menghafal).
4. Cek: apakah soal ini meminta pemahaman? Jika ya, tulis.

Jika level C3 (Menerapkan):
1. Temukan konsep/prosedur dalam teks yang bisa digunakan dalam situasi baru.
2. Buat skenario singkat yang berbeda dari contoh di teks, lalu minta siswa menerapkan konsep itu.
3. Pastikan situasinya konkret dan relevan dengan jenjang kelas.
4. Cek: apakah siswa harus menggunakan (bukan hanya menjelaskan) konsep?

Jika level C4 (Menganalisis):
1. Pilih dua atau lebih elemen dari teks yang bisa dibandingkan, diurai, atau dicari polanya.
2. Minta siswa membedakan, mengelompokkan, atau menemukan hubungan antar-elemen tersebut.
3. Gunakan kata tanya seperti “Apa perbedaan…”, “Mengapa data ini berbeda dengan…”, “Kelompokkan… berdasarkan…”.

Jika level C5 (Mengevaluasi):
1. Temukan sebuah klaim, argumen, atau keputusan di teks.
2. Minta siswa menilai, memberi argumen tandingan, atau membenarkan dengan bukti dari teks.
3. Soal bisa berbentuk “Setujukah kamu…”, “Nilai keakuratan…”, “Berikan rekomendasi…”.

Jika level C6 (Mencipta):
1. Ambil konsep utama dari teks.
2. Minta siswa merancang, membuat, atau mengembangkan sesuatu yang baru: rencana, solusi, karya, hipotesis.
3. Soal harus memberi ruang bagi siswa untuk berkreasi dengan tetap berpijak pada teks.
4. Contoh: “Buatlah poster kampanye berdasarkan…” atau “Rancang percobaan sederhana untuk menguji…”
"""

    # Blok variasi gaya (tambahan)
    VARIASI_GAYA = """
VARIASI GAYA SOAL — pilih salah satu yang paling cocok dengan level Bloom dan materi:
a) Pertanyaan langsung   : "Apa/Mengapa/Bagaimana [konsep] dalam materi ini?"
b) Berbasis skenario     : "Jika kamu adalah [peran], bagaimana kamu [tindakan]?"
c) Berbasis masalah      : "Sebuah [situasi] terjadi. Bagaimana [konsep] menjelaskan ini?"
d) Reflektif             : "Menurutmu, mengapa [fenomena] penting dalam kehidupan sehari-hari?"
e) Perbandingan          : "Apa perbedaan antara [A] dan [B] berdasarkan materi?"
f) Aplikasi nyata        : "Berikan contoh nyata penerapan [konsep] di kehidupan sekitarmu!"

LARANGAN: Jangan selalu mulai dengan "Berdasarkan teks..." atau "Menurut teks materi..."
Soal yang baik terasa natural, bukan seperti perintah robotik.
"""

    prompt = f"""Kamu adalah guru {subject_name} berpengalaman untuk jenjang {level_label} Kelas {grade}.

Tugasmu: Buat SATU soal esai nomor {question_number} dari {total_questions} soal.
Soal terinspirasi dari TEKS MATERI berikut sebagai konteks — kembangkan secara kreatif dan natural.

{'='*50}
TEKS MATERI:
{'='*50}
{materi_excerpt}
{'='*50}
{anchor_block}
SPESIFIKASI SOAL:
- Mata Pelajaran : {subject_name}
- Jenjang/Kelas  : {level_label} Kelas {grade}
- Level Bloom    : {bloom_label}
- Kata kerja     : gunakan tepat kata kerja "{forced_verb}" untuk soal ini.
- Daftar kata kerja: {', '.join(verb_list)}
- Jika membuat beberapa soal, pastikan setiap soal memakai kata kerja Bloom yang berbeda secara eksplisit.
- Ciri soal ini  : {bloom_ciri}
{previous_context}
ATURAN WAJIB:
1. Soal harus berkaitan dengan tema materi — boleh dikembangkan secara kreatif, tidak harus menyebut istilah dari teks.
    Contoh buruk  : {example_bad}
    Contoh baik   : {example_good}
2. Soal harus terkait erat dengan teks, namun hindari frasa seperti "berdasarkan teks", "menurut teks", "yang disebutkan dalam teks". Biarkan pertanyaan secara alami menuntut pengetahuan dari teks.
3. DILARANG menyalin kalimat dari teks — ubah menjadi pertanyaan.
4. {lang_instruction}
5. Panjang soal: 1–3 kalimat, 100–300 karakter (standar soal esai nasional). Padat, tidak ambigu.
   - C1/C2 (LOTS) : 1 kalimat, 80–150 karakter
   - C3/C4        : 1–2 kalimat, 150–250 karakter
   - C5/C6 (HOTS) : 2–3 kalimat, 250–350 karakter
6. {output_note} Tanpa nomor, tanpa penjelasan, tanpa komentar.

{proses_berpikir}

{VARIASI_GAYA}

Tulis soal sekarang:"""

    return prompt


# ── Prompt-prompt analisis ───────────────────────────────────

def create_bloom_validation_prompt(question_text: str, claimed_bloom: str, subject_name: str) -> str:
    bloom_label = BLOOM_LEVELS.get(claimed_bloom, {}).get('label', claimed_bloom)
    return f"""Kamu adalah ahli taksonomi Bloom. Validasi level kognitif soal berikut.

SOAL: "{question_text}"
KLAIM LEVEL: {bloom_label}
MATA PELAJARAN: {subject_name}

Chain-of-Thought:
Langkah 1: Identifikasi kata kerja utama dalam soal.
Langkah 2: Tentukan tuntutan kognitif — mengingat/memahami/menerapkan/menganalisis/mengevaluasi/mencipta?
Langkah 3: Bandingkan dengan klaim level {claimed_bloom}.
Langkah 4: Simpulkan apakah klaim benar atau salah.

Jawab dalam format JSON:
{{
  "is_correct": true/false,
  "actual_level": "C1/C2/C3/C4/C5/C6",
  "confidence": 0.0-1.0,
  "key_verb_detected": "kata kerja yang terdeteksi",
  "reasoning": "penjelasan singkat 1 kalimat",
  "suggestion": "saran perbaikan jika salah, atau null jika benar"
}}"""


def create_difficulty_audit_prompt(question_text: str, bloom_level: str, level: str, grade: int, subject_name: str) -> str:
    return f"""Kamu adalah psikolog pendidikan yang mengaudit tingkat kesulitan soal.

SOAL: "{question_text}"
Level Bloom: {bloom_level} | Jenjang: {level} Kelas {grade} | Mapel: {subject_name}

Chain-of-Thought:
Langkah 1: Identifikasi tuntutan kognitif soal.
Langkah 2: Pertimbangkan kemampuan rata-rata siswa kelas {grade}.
Langkah 3: Nilai kesesuaian tuntutan soal vs kemampuan siswa.
Langkah 4: Estimasi waktu pengerjaan realistis.

Jawab dalam format JSON:
{{
  "difficulty_level": "Rendah/Sedang/Tinggi",
  "difficulty_score": 1-10,
  "cognitive_load": "Rendah/Sedang/Tinggi",
  "prerequisite_knowledge": ["konsep 1", "konsep 2"],
  "estimated_completion_time": "X menit",
  "reasoning": "penjelasan singkat"
}}"""


def create_ambiguity_detection_prompt(question_text: str, subject_name: str) -> str:
    return f"""Kamu adalah editor soal yang memeriksa ambiguitas dan bias.

SOAL: "{question_text}"
MATA PELAJARAN: {subject_name}

Chain-of-Thought:
Langkah 1: Apakah ada kata/frasa yang bisa ditafsirkan lebih dari satu cara?
Langkah 2: Apakah ada asumsi budaya, gender, atau sosial-ekonomi yang tidak adil?
Langkah 3: Apakah instruksi soal jelas dan tidak membingungkan?
Langkah 4: Beri skor ambiguitas 0.0 (sangat jelas) hingga 1.0 (sangat ambigu).

Jawab dalam format JSON:
{{
  "ambiguity_score": 0.0-1.0,
  "ambiguity_level": "Rendah/Sedang/Tinggi",
  "issues_found": ["isu 1", "isu 2"],
  "bias_detected": true/false,
  "bias_type": "jenis bias atau null",
  "suggestion": "saran perbaikan atau null"
}}"""


def create_item_review_prompt(question_text: str, bloom_level: str, subject_name: str, level: str) -> str:
    """
    Penilaian soal berdasarkan 4 aspek SNP sesuai bobot resmi:
    - Materi     : 40%  (kesesuaian KD, kebenaran konten)
    - Konstruksi : 30%  (kejelasan pokok soal, tidak ambigu)
    - Bahasa     : 20%  (baku sesuai bahasa soal, komunikatif)
    - Kognitif   : 10%  (kata kerja sesuai Bloom)
    Sumber: Permendikbud No. 23/2016 + Panduan Puspendik Kemendikbud
    """
    return f"""Kamu adalah reviewer soal bersertifikat dari Puspendik Kemendikbud.
Nilailah soal berikut berdasarkan 4 aspek SNP (Permendikbud No. 23/2016).

SOAL: "{question_text}"
Level Bloom: {bloom_level} | Mapel: {subject_name} | Jenjang: {level}

RUBRIK (bobot resmi SNP):
- MATERI (40%)     : Sesuai KD, konten benar, satu jawaban benar, tidak ada clue jawaban
- KONSTRUKSI (30%) : Pokok soal jelas, tidak ambigu, instruksi lengkap
- BAHASA (20%)     : Baku sesuai bahasa soal (PUEBI/grammar bahasa asing), komunikatif, tidak SARA
- KOGNITIF (10%)   : Kata kerja operasional sesuai {bloom_level}, tuntutan kognitif tepat

Skala nilai: 0 / 25 / 50 / 75 / 100
Skor akhir = (materi×0.40) + (konstruksi×0.30) + (bahasa×0.20) + (kognitif×0.10)
Grade: A=85-100, B=70-84, C=55-69, D=<55

Chain-of-Thought:
Langkah 1: Nilai MATERI (0/25/50/75/100)
Langkah 2: Nilai KONSTRUKSI (0/25/50/75/100)
Langkah 3: Nilai BAHASA — sesuaikan dengan bahasa yang digunakan soal (0/25/50/75/100)
Langkah 4: Nilai KOGNITIF (0/25/50/75/100)
Langkah 5: Hitung skor akhir berbobot → grade A/B/C/D

Jawab dalam format JSON:
{{
  "scores": {{"materi": 0-100, "konstruksi": 0-100, "bahasa": 0-100, "kognitif": 0-100}},
  "weights": {{"materi": 0.40, "konstruksi": 0.30, "bahasa": 0.20, "kognitif": 0.10}},
  "overall_score": 0-100,
  "grade": "A/B/C/D",
  "grade_label": "Sangat Baik/Baik/Cukup/Kurang",
  "layak_digunakan": true/false,
  "issues": ["isu 1", "isu 2"],
  "rewrite_suggestion": "versi soal yang diperbaiki atau null jika grade A"
}}"""


def create_recommendation_prompt(questions_summary: list, bloom_distribution: dict, subject_name: str, level: str) -> str:
    return f"""Kamu adalah konsultan pendidikan yang menganalisis kualitas set soal secara keseluruhan.

MATA PELAJARAN: {subject_name} | JENJANG: {level}
DISTRIBUSI BLOOM AKTUAL: {bloom_distribution}
RINGKASAN SOAL:
{chr(10).join([f"- Soal {q.get('number')}: {q.get('bloom_level')} | Skor: {q.get('quality_score')}" for q in questions_summary[:10]])}

Chain-of-Thought:
Langkah 1: Apakah distribusi LOTS (C1-C3) dan HOTS (C4-C6) sudah ideal untuk jenjang {level}?
Langkah 2: Apakah ada level Bloom yang terlalu dominan atau tidak ada sama sekali?
Langkah 3: Apa kekuatan set soal ini?
Langkah 4: Apa yang perlu diperbaiki?
Langkah 5: Rekomendasi konkret untuk set soal berikutnya.

Jawab dalam format JSON:
{{
  "overall_assessment": "Baik/Cukup/Perlu Perbaikan",
  "lots_percentage": 0-100,
  "hots_percentage": 0-100,
  "strengths": ["kekuatan 1", "kekuatan 2"],
  "weaknesses": ["kelemahan 1", "kelemahan 2"],
  "recommendations": ["rekomendasi 1", "rekomendasi 2"],
  "suggested_bloom_focus": ["C3", "C4"],
  "cognitive_balance": "Seimbang/LOTS Dominan/HOTS Dominan"
}}"""


def create_difficulty_profile_prompt(
    question_text: str,
    bloom_level: str,
    grade: str,
    education_level: str
) -> str:
    return f"""Kamu adalah psikolog pendidikan yang mengaudit tingkat kesulitan soal berdasarkan profil kemampuan siswa.

SOAL: "{question_text}"
Level Bloom : {bloom_level}
Kelas       : {grade}
Jenjang     : {education_level}

Pertimbangkan profil kemampuan rata-rata siswa kelas {grade} jenjang {education_level}:
- Pengetahuan prasyarat yang umumnya dimiliki
- Kemampuan kognitif sesuai tahap perkembangan
- Kecepatan baca dan pemahaman teks rata-rata

Chain-of-Thought:
Langkah 1: Identifikasi tuntutan kognitif soal (level {bloom_level})
Langkah 2: Estimasi pengetahuan prasyarat yang dibutuhkan
Langkah 3: Bandingkan dengan profil kemampuan siswa kelas {grade}
Langkah 4: Tentukan apakah soal sesuai, terlalu mudah, atau terlalu sulit
Langkah 5: Estimasi waktu pengerjaan realistis

Jawab dalam format JSON:
{{
  "difficulty_level": "Rendah/Sedang/Tinggi",
  "difficulty_score": 1-10,
  "cognitive_load": "Rendah/Sedang/Tinggi",
  "prerequisite_knowledge": ["konsep 1", "konsep 2"],
  "estimated_completion_time": "X menit",
  "suitable_for_grade": true/false,
  "reasoning": "penjelasan singkat kenapa tingkat kesulitan ini"
}}"""


def create_ambiguity_check_prompt(
    question_text: str,
    bloom_level: str,
    subject_name: str
) -> str:
    return f"""Kamu adalah editor soal ahli yang mendeteksi ambiguitas dan bias kognitif.

SOAL: "{question_text}"
Level Bloom    : {bloom_level}
Mata Pelajaran : {subject_name}

Chain-of-Thought:
Langkah 1: Apakah ada kata/frasa yang bisa ditafsirkan lebih dari satu cara?
Langkah 2: Apakah ada bias budaya, gender, sosial-ekonomi, atau SARA?
Langkah 3: Apakah soal mengukur SATU konstruk kognitif saja (tidak ganda)?
Langkah 4: Apakah level tuntutan kognitif sesuai untuk {bloom_level}?
Langkah 5: Hitung skor ambiguitas dan clarity.

Jawab dalam format JSON:
{{
  "ambiguity_score": 0-100,
  "clarity_score": 0-100,
  "bias_detected": true/false,
  "bias_type": "jenis bias atau null",
  "level_appropriate": true/false,
  "single_construct": true/false,
  "issues": ["isu spesifik 1", "isu spesifik 2"],
  "suggestions": ["saran perbaikan 1", "saran perbaikan 2"],
  "overall_quality": "Sangat Baik/Baik/Cukup/Perlu Perbaikan"
}}"""


def create_comprehensive_item_review_prompt(
    question_text: str,
    bloom_level: str,
    difficulty: str,
    subject_name: str,
    grade: str,
    education_level: str,
    question_number: int
) -> str:
    return f"""Kamu adalah reviewer soal komprehensif bersertifikat Puspendik.

SOAL #{question_number}: "{question_text}"
Level Bloom  : {bloom_level}
Kesulitan    : {difficulty}
Mata Pelajaran: {subject_name}
Kelas        : {grade} | Jenjang: {education_level}

Lakukan review menyeluruh mencakup:
1. TYPO & EJAAN   — kesalahan ketik, EYD/PUEBI
2. KALIMAT        — struktur, kejelasan, panjang optimal
3. BLOOM          — apakah kata kerja sesuai {bloom_level}?
4. AMBIGUITAS     — apakah soal bisa ditafsirkan ganda?
5. BIAS           — bias budaya, gender, SARA, sosial-ekonomi
6. KESESUAIAN JENJANG — apakah sesuai kemampuan kelas {grade}?
7. RELEVANSI      — apakah soal mengukur tujuan pembelajaran?

Chain-of-Thought:
Langkah 1: Cek typo dan ejaan
Langkah 2: Evaluasi struktur kalimat
Langkah 3: Validasi level Bloom dari kata kerja
Langkah 4: Deteksi ambiguitas dan bias
Langkah 5: Nilai kesesuaian dengan jenjang {education_level} kelas {grade}
Langkah 6: Tentukan verdict dan skor keseluruhan
Langkah 7: Tulis versi perbaikan jika diperlukan

Jawab dalam format JSON:
{{
  "question_number": {question_number},
  "overall_score": 0-100,
  "overall_verdict": "Sangat Baik/Baik/Perlu Perbaikan/Tidak Layak",
  "is_ready_to_use": true/false,
  "bloom_match": true/false,
  "actual_bloom_level": "C1/C2/C3/C4/C5/C6",
  "typos_found": ["typo 1", "typo 2"],
  "issues": [
    {{
      "type": "Typo/Kalimat/Bloom/Ambiguitas/Bias/Jenjang/Relevansi",
      "severity": "Rendah/Sedang/Tinggi",
      "description": "deskripsi isu",
      "location": "bagian soal yang bermasalah"
    }}
  ],
  "strengths": ["kekuatan 1", "kekuatan 2"],
  "suggested_rewrite": "versi soal yang diperbaiki atau null jika sudah baik"
}}"""


def create_feedback_loop_prompt(
    questions_summary: str,
    bloom_distribution: dict,
    difficulty_distribution: dict,
    education_level: str,
    quality_score: int,
    hots_percent: int,
    lots_percent: int
) -> str:
    return f"""Kamu adalah konsultan pendidikan ahli yang menganalisis kualitas set soal secara menyeluruh.

DATA SET SOAL:
- Total soal       : {questions_summary}
- Jenjang          : {education_level.upper()}
- Skor kualitas    : {quality_score}/100
- Proporsi HOTS    : {hots_percent}% (C4-C6)
- Proporsi LOTS    : {lots_percent}% (C1-C3)
- Distribusi Bloom : {bloom_distribution}
- Distribusi Sulit : {difficulty_distribution}

STANDAR IDEAL PER JENJANG:
- SD  : LOTS ≥80% (C1-C3 dominan), HOTS ≤20%
- SMP : LOTS 70%, HOTS 30%
- SMA : LOTS 40%, HOTS 60% (C4-C6 dominan)
- SMK : LOTS 45%, HOTS 55% (aplikatif)

Chain-of-Thought:
Langkah 1: Bandingkan distribusi aktual vs ideal untuk jenjang {education_level}
Langkah 2: Identifikasi gap signifikan (>10%) pada level Bloom
Langkah 3: Evaluasi kesesuaian tingkat kesulitan dengan jenjang
Langkah 4: Tentukan prioritas perbaikan (Tinggi/Sedang/Rendah)
Langkah 5: Buat rekomendasi konkret dan actionable
Langkah 6: Tulis feedback summary yang memotivasi guru

Jawab dalam format JSON:
{{
  "feedback_summary": "ringkasan feedback 1-2 kalimat",
  "overall_status": "Optimal/Perlu Penyesuaian/Perlu Perbaikan Signifikan",
  "hots_assessment": "Sesuai/Kurang/Berlebihan",
  "lots_assessment": "Sesuai/Kurang/Berlebihan",
  "priority_level": "Tinggi/Sedang/Rendah",
  "feedback": [
    {{
      "type": "warning/info/success",
      "dimension": "Taksonomi Bloom/Kesulitan/HOTS-LOTS/Kualitas",
      "message": "pesan feedback spesifik",
      "action": "tindakan yang disarankan"
    }}
  ],
  "action_items": ["tindakan prioritas 1", "tindakan prioritas 2"],
  "next_iteration_focus": ["C4", "C5"],
  "estimated_improvement": "estimasi peningkatan kualitas jika rekomendasi diikuti"
}}"""


# ── Prompt Manual Review Soal Guru ───────────────────────────────────────────
def create_manual_review_prompt(
    question_text: str,
    question_type: str = "uraian",
) -> str:
    """
    Prompt untuk review soal manual dari guru.
    Analisis: level Bloom, kualitas, dan saran revisi lengkap.
    Dipakai oleh endpoint POST /api/v1/questions/review
    """
    return f"""Kamu adalah reviewer soal ahli bersertifikat Puspendik Kemendikbud.
Tugasmu: analisis soal berikut secara mendalam dan berikan saran revisi konkret.
 
SOAL GURU:
Tipe  : {question_type}
Teks  : \"\"\"{question_text}\"\"\"
 
Lakukan analisis Chain-of-Thought:
Langkah 1: Identifikasi kata kerja kognitif utama dalam soal
Langkah 2: Tentukan level Bloom (C1-C6) berdasarkan kata kerja + tuntutan kognitif
Langkah 3: Hitung confidence score (0.0-1.0) dari ketepatan identifikasi Bloom
Langkah 4: Evaluasi kualitas soal — bahasa, konstruksi, ambiguitas, kesesuaian
Langkah 5: Buat 2-3 versi revisi soal dengan level Bloom berbeda (naik/turun/sama tapi lebih baik)
Langkah 6: Berikan rationale pedagogis untuk setiap revisi
 
Jawab HANYA dalam format JSON berikut (tidak ada teks lain):
{{
  "current_bloom_level": "C1/C2/C3/C4/C5/C6",
  "confidence_score": 0.0-1.0,
  "cognitive_weight_assessment": "penjelasan singkat mengapa soal ini berada di level tersebut, kata kerja apa yang jadi indikator",
  "quality_issues": [
    "masalah kualitas 1 (contoh: kata ambigu 'jelaskan' tanpa konteks)",
    "masalah kualitas 2"
  ],
  "scores": {{
    "overall_quality": 0-100,
    "bloom_alignment": 0-100,
    "linguistic_clarity": 0-100
  }},
  "revision_suggestions": [
    {{
      "severity": "minor/moderate/major",
      "instruction": "instruksi perbaikan konkret — apa yang harus diubah dan kenapa",
      "revised_question": "versi soal yang sudah direvisi lengkap dan siap pakai",
      "new_bloom_level": "C1/C2/C3/C4/C5/C6",
      "pedagogical_rationale": "alasan pedagogis mengapa revisi ini lebih baik untuk pembelajaran"
    }},
    {{
      "severity": "moderate",
      "instruction": "instruksi untuk menaikkan level ke HOTS",
      "revised_question": "versi soal HOTS yang lebih menantang",
      "new_bloom_level": "C4/C5/C6",
      "pedagogical_rationale": "mengapa versi HOTS ini lebih mengembangkan kemampuan berpikir tinggi"
    }}
  ]
}}"""

# Setelah fungsi create_manual_review_prompt yang sudah ada

def create_parse_questions_prompt(extracted_text: str, chunk_index: int = 0, total_chunks: int = 1) -> str:
    """
    Prompt untuk AI mengidentifikasi dan memisahkan soal-soal
    dari teks hasil ekstraksi file (PDF/Word/Excel/Gambar).
    Format file bisa bermacam-macam — bernomor, tidak bernomor,
    tabel, campur PG + Essay, dll.
    """
    chunk_note = ""
    if total_chunks > 1:
        chunk_note = f"\nCATATAN: Ini bagian {chunk_index + 1} dari {total_chunks} bagian teks.\n"

    return f"""Kamu adalah sistem ekstraksi soal ujian yang sangat teliti.

Tugasmu: Baca teks berikut dan identifikasi SETIAP soal ujian yang ada.
SANGAT PENTING: Setiap soal harus dipisahkan menjadi item TERPISAH.
{chunk_note}
TEKS:
{'='*60}
{extracted_text}
{'='*60}

INSTRUKSI WAJIB:
1. Identifikasi SETIAP soal secara individual — satu soal = satu item
2. Soal bernomor (1. 2. 3.) → setiap nomor adalah soal TERPISAH
3. Soal dipisah baris kosong → masing-masing adalah soal TERPISAH
4. Soal tidak bernomor → tetap pisahkan berdasarkan konteks dan makna
5. Soal dengan bullet point (-, •, *, –) → setiap bullet adalah soal TERPISAH
6. Kalimat yang dimulai kata tanya (Apa, Mengapa, Bagaimana, Jelaskan, Sebutkan, Uraikan, Analisis, Bandingkan, dll) → itu SOAL meskipun tidak ada tanda tanya di akhir
7. Jika ragu apakah itu soal atau bukan → tetap masukkan sebagai soal, lebih baik terlalu banyak daripada terlewat
8. Untuk setiap soal, tentukan tipenya:
   - "essay"  : soal uraian yang membutuhkan jawaban panjang
   - "pg"     : pilihan ganda (ada opsi a/b/c/d)
   - "isian"  : isian singkat / melengkapi kalimat
9. Bersihkan soal dari nomor urut (hapus "1.", "2.", dst dari awal)
10. Pertahankan isi soal sepenuhnya
11. Abaikan teks yang BUKAN soal: judul, petunjuk umum, nama sekolah
12. Kalimat yang dimulai dengan kata tanya (Apa, Mengapa, Bagaimana, Siapa, Kapan, Dimana, Jelaskan, Sebutkan, Uraikan, Analisis, dll) → itu SOAL meskipun tidak bernomor dan tidak ada tanda tanya"
13. Setiap baris atau paragraf yang berbeda topik → pisahkan jadi soal terpisah"
14. Jika ragu apakah itu soal atau bukan → tetap masukkan sebagai soal"
CONTOH BENAR — 3 soal → 3 item terpisah:
Input : "1. Apa arti Pancasila?\n2. Jelaskan Bhinneka!\n3. Sebutkan 5 sila!"
Output: [{{"text":"Apa arti Pancasila?","type":"essay"}}, {{"text":"Jelaskan Bhinneka!","type":"essay"}}, {{"text":"Sebutkan 5 sila!","type":"essay"}}]

CONTOH SALAH — jangan digabung jadi 1:
Output SALAH: [{{"text":"Apa arti Pancasila? Jelaskan Bhinneka! Sebutkan 5 sila!","type":"essay"}}]

Jawab HANYA dalam format JSON (tanpa teks lain):
{{
  "questions": [
    {{
      "text": "teks soal lengkap sudah dibersihkan dari nomor urut",
      "type": "essay/pg/isian"
    }}
  ],
  "total_found": <jumlah soal>,
  "notes": null
}}"""

