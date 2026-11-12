# backend/app/utils/constants.py

EDUCATION_LEVELS = {
    # Umum
    'sd':  {'label': 'Sekolah Dasar (SD)', 'grades': [1,2,3,4,5,6]},
    'smp': {'label': 'Sekolah Menengah Pertama (SMP)', 'grades': [7,8,9]},
    'sma': {'label': 'Sekolah Menengah Atas (SMA)', 'grades': [10,11,12]},
    'smk': {'label': 'Sekolah Menengah Kejuruan (SMK)', 'grades': [10,11,12]},
    # Madrasah
    'mi':  {'label': 'Madrasah Ibtidaiyah (MI)', 'grades': [1,2,3,4,5,6]},
    'mts': {'label': 'Madrasah Tsanawiyah (MTs)', 'grades': [7,8,9]},
    'ma':  {'label': 'Madrasah Aliyah (MA)', 'grades': [10,11,12]},
    'mak': {'label': 'Madrasah Aliyah Kejuruan (MAK)', 'grades': [10,11,12]},
    # Pendidikan Kesetaraan
    'paket_a': {'label': 'Paket A (Setara SD)', 'grades': [1,2,3,4,5,6]},
    'paket_b': {'label': 'Paket B (Setara SMP)', 'grades': [7,8,9]},
    'paket_c': {'label': 'Paket C (Setara SMA)', 'grades': [10,11,12]},
    # Khusus
    'slb': {'label': 'Sekolah Luar Biasa (SLB)', 'grades': [1,2,3,4,5,6,7,8,9,10,11,12]},
    'smpit': {'label': 'SMP Islam Terpadu (SMPIT)', 'grades': [7,8,9]},
    'smait': {'label': 'SMA Islam Terpadu (SMAIT)', 'grades': [10,11,12]},
}

SUBJECTS_BY_LEVEL = {

    # ─────────────────────────────────────────
    # SD
    # ─────────────────────────────────────────
    'sd': [
        {'code': 'matematika_sd',           'name': 'Matematika',                   'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_indonesia_sd',     'name': 'Bahasa Indonesia',             'bloomFocus': ['C1','C2','C3']},
        {'code': 'ppkn_sd',                 'name': 'PPKn',                         'bloomFocus': ['C1','C2','C3']},
        {'code': 'ipa_sd',                  'name': 'Ilmu Pengetahuan Alam (IPA)',  'bloomFocus': ['C1','C2','C3']},
        {'code': 'ips_sd',                  'name': 'Ilmu Pengetahuan Sosial (IPS)','bloomFocus': ['C1','C2','C3']},
        {'code': 'seni_budaya_sd',          'name': 'Seni Budaya & Prakarya (SBdP)','bloomFocus': ['C1','C2','C3']},
        {'code': 'pjok_sd',                 'name': 'PJOK',                         'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_inggris_sd',       'name': 'Bahasa Inggris',               'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_daerah_sd',        'name': 'Bahasa Daerah',                'bloomFocus': ['C1','C2','C3']},
        {'code': 'pai_sd',                  'name': 'Pendidikan Agama Islam & Budi Pekerti', 'bloomFocus': ['C1','C2','C3']},
        {'code': 'pak_sd',                  'name': 'Pendidikan Agama Kristen & Budi Pekerti','bloomFocus': ['C1','C2','C3']},
        {'code': 'pak_katolik_sd',          'name': 'Pendidikan Agama Katolik & Budi Pekerti','bloomFocus': ['C1','C2','C3']},
        {'code': 'pag_hindu_sd',            'name': 'Pendidikan Agama Hindu & Budi Pekerti', 'bloomFocus': ['C1','C2','C3']},
        {'code': 'pag_budha_sd',            'name': 'Pendidikan Agama Buddha & Budi Pekerti','bloomFocus': ['C1','C2','C3']},
        {'code': 'tematik_sd',              'name': 'Pembelajaran Tematik Terpadu', 'bloomFocus': ['C1','C2','C3']},
    ],

    # ─────────────────────────────────────────
    # SMP
    # ─────────────────────────────────────────
    'smp': [
        {'code': 'matematika_smp',          'name': 'Matematika',                   'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'bahasa_indonesia_smp',    'name': 'Bahasa Indonesia',             'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'bahasa_inggris_smp',      'name': 'Bahasa Inggris',               'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'ppkn_smp',                'name': 'PPKn',                         'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'ipa_smp',                 'name': 'Ilmu Pengetahuan Alam (IPA)',  'bloomFocus': ['C2','C3','C4']},
        {'code': 'ips_smp',                 'name': 'Ilmu Pengetahuan Sosial (IPS)','bloomFocus': ['C2','C3','C4']},
        {'code': 'seni_budaya_smp',         'name': 'Seni Budaya',                  'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'pjok_smp',                'name': 'PJOK',                         'bloomFocus': ['C1','C2','C3']},
        {'code': 'prakarya_smp',            'name': 'Prakarya',                     'bloomFocus': ['C2','C3','C4']},
        {'code': 'informatika_smp',         'name': 'Informatika',                  'bloomFocus': ['C2','C3','C4']},
        {'code': 'pai_smp',                 'name': 'Pendidikan Agama Islam & Budi Pekerti', 'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'pak_smp',                 'name': 'Pendidikan Agama Kristen & Budi Pekerti','bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'pak_katolik_smp',         'name': 'Pendidikan Agama Katolik & Budi Pekerti','bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_daerah_smp',       'name': 'Bahasa Daerah',                'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_arab_smp',         'name': 'Bahasa Arab',                  'bloomFocus': ['C1','C2','C3']},
        {'code': 'bimbingan_konseling_smp', 'name': 'Bimbingan Konseling',          'bloomFocus': ['C2','C3','C4']},
    ],

    # ─────────────────────────────────────────
    # SMA
    # ─────────────────────────────────────────
    'sma': [
        # Wajib A
        {'code': 'ppkn_sma',                    'name': 'PPKn',                         'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'bahasa_indonesia_sma',        'name': 'Bahasa Indonesia',             'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'matematika_wajib_sma',        'name': 'Matematika Wajib',             'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'sejarah_indonesia_sma',       'name': 'Sejarah Indonesia',            'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'bahasa_inggris_sma',          'name': 'Bahasa Inggris',               'bloomFocus': ['C2','C3','C4','C5','C6']},
        # Wajib B
        {'code': 'seni_budaya_sma',             'name': 'Seni Budaya',                  'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'pjok_sma',                    'name': 'PJOK',                         'bloomFocus': ['C2','C3','C4']},
        {'code': 'prakarya_kewirausahaan_sma',  'name': 'Prakarya & Kewirausahaan',     'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'informatika_sma',             'name': 'Informatika',                  'bloomFocus': ['C3','C4','C5','C6']},
        # Peminatan MIPA
        {'code': 'matematika_peminatan_sma',    'name': 'Matematika Peminatan',         'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'biologi_sma',                 'name': 'Biologi',                      'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'fisika_sma',                  'name': 'Fisika',                       'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'kimia_sma',                   'name': 'Kimia',                        'bloomFocus': ['C2','C3','C4','C5','C6']},
        # Peminatan IPS
        {'code': 'geografi_sma',                'name': 'Geografi',                     'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'sejarah_peminatan_sma',       'name': 'Sejarah Peminatan',            'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'sosiologi_sma',               'name': 'Sosiologi',                    'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'ekonomi_sma',                 'name': 'Ekonomi',                      'bloomFocus': ['C2','C3','C4','C5']},
        # Peminatan Bahasa & Budaya
        {'code': 'bahasa_sastra_indonesia_sma', 'name': 'Bahasa & Sastra Indonesia',    'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'bahasa_sastra_inggris_sma',   'name': 'Bahasa & Sastra Inggris',      'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'bahasa_jerman_sma',           'name': 'Bahasa Jerman',                'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_perancis_sma',         'name': 'Bahasa Perancis',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_jepang_sma',           'name': 'Bahasa Jepang',                'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_mandarin_sma',         'name': 'Bahasa Mandarin',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_arab_sma',             'name': 'Bahasa Arab',                  'bloomFocus': ['C2','C3','C4']},
        {'code': 'antropologi_sma',             'name': 'Antropologi',                  'bloomFocus': ['C3','C4','C5','C6']},
        # Lintas Minat / Pendalaman
        {'code': 'pai_sma',                     'name': 'Pendidikan Agama Islam & Budi Pekerti','bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'pak_sma',                     'name': 'Pendidikan Agama Kristen & Budi Pekerti','bloomFocus': ['C2','C3','C4','C5']},
    ],

    # ─────────────────────────────────────────
    # SMK — dibagi per bidang keahlian
    # ─────────────────────────────────────────
    'smk': [
        # Umum (semua jurusan)
        {'code': 'ppkn_smk',                    'name': 'PPKn',                         'bloomFocus': ['C3','C4','C5']},
        {'code': 'bahasa_indonesia_smk',        'name': 'Bahasa Indonesia',             'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'bahasa_inggris_smk',          'name': 'Bahasa Inggris',               'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'matematika_smk',              'name': 'Matematika',                   'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'sejarah_indonesia_smk',       'name': 'Sejarah Indonesia',            'bloomFocus': ['C2','C3','C4']},
        {'code': 'pjok_smk',                    'name': 'PJOK',                         'bloomFocus': ['C1','C2','C3']},
        {'code': 'seni_budaya_smk',             'name': 'Seni Budaya',                  'bloomFocus': ['C2','C3','C4']},
        {'code': 'pai_smk',                     'name': 'Pendidikan Agama Islam & Budi Pekerti','bloomFocus': ['C2','C3','C4']},
        # Teknologi & Rekayasa
        {'code': 'teknik_otomotif_smk',         'name': 'Teknik Otomotif',              'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'teknik_elektronika_smk',      'name': 'Teknik Elektronika',           'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'teknik_listrik_smk',          'name': 'Teknik Listrik',               'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'teknik_mesin_smk',            'name': 'Teknik Mesin (Pemesinan)',     'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'teknik_bangunan_smk',         'name': 'Teknik Bangunan / Konstruksi', 'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'teknik_las_smk',              'name': 'Teknik Pengelasan',            'bloomFocus': ['C3','C4','C5']},
        {'code': 'teknik_refrigerasi_smk',      'name': 'Teknik Pendingin & Tata Udara','bloomFocus': ['C3','C4','C5']},
        # Teknologi Informasi & Komunikasi
        {'code': 'rekayasa_perangkat_lunak_smk','name': 'Rekayasa Perangkat Lunak (RPL)','bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'teknik_komputer_jaringan_smk','name': 'Teknik Komputer & Jaringan (TKJ)','bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'multimedia_smk',              'name': 'Multimedia',                   'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'sistem_informatika_smk',      'name': 'Sistem Informatika Jaringan & Aplikasi','bloomFocus': ['C3','C4','C5','C6']},
        # Bisnis & Manajemen
        {'code': 'akuntansi_smk',               'name': 'Akuntansi & Keuangan Lembaga', 'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'administrasi_perkantoran_smk','name': 'Otomatisasi & Tata Kelola Perkantoran','bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'pemasaran_smk',               'name': 'Bisnis Daring & Pemasaran',    'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'perbankan_smk',               'name': 'Perbankan & Keuangan Mikro',   'bloomFocus': ['C3','C4','C5']},
        {'code': 'logistik_smk',                'name': 'Manajemen Logistik',           'bloomFocus': ['C3','C4','C5']},
        # Pariwisata
        {'code': 'perhotelan_smk',              'name': 'Perhotelan',                   'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'tata_boga_smk',               'name': 'Tata Boga (Kuliner)',          'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'tata_busana_smk',             'name': 'Tata Busana (Fashion Design)', 'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'tata_kecantikan_smk',         'name': 'Tata Kecantikan',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'usaha_perjalanan_wisata_smk', 'name': 'Usaha Perjalanan Wisata',      'bloomFocus': ['C3','C4','C5']},
        # Kesehatan
        {'code': 'keperawatan_smk',             'name': 'Asisten Keperawatan',          'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'farmasi_smk',                 'name': 'Farmasi Klinis & Komunitas',   'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'teknologi_laboratorium_smk',  'name': 'Teknologi Laboratorium Medik', 'bloomFocus': ['C3','C4','C5']},
        # Agribisnis & Agroteknologi
        {'code': 'agribisnis_tanaman_smk',      'name': 'Agribisnis Tanaman',           'bloomFocus': ['C3','C4','C5']},
        {'code': 'agribisnis_ternak_smk',       'name': 'Agribisnis Ternak',            'bloomFocus': ['C3','C4','C5']},
        {'code': 'teknologi_pengolahan_pangan_smk','name': 'Teknologi Pengolahan Hasil Pertanian','bloomFocus': ['C3','C4','C5','C6']},
        # Seni & Industri Kreatif
        {'code': 'desain_komunikasi_visual_smk','name': 'Desain Komunikasi Visual (DKV)','bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'animasi_smk',                 'name': 'Animasi',                      'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'broadcasting_smk',            'name': 'Produksi Film & Program Televisi','bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'kriya_smk',                   'name': 'Kriya (Kerajinan)',             'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'seni_pertunjukan_smk',        'name': 'Seni Pertunjukan',             'bloomFocus': ['C3','C4','C5','C6']},
    ],

    # ─────────────────────────────────────────
    # MI (Madrasah Ibtidaiyah) — seperti SD + mapel PAI lengkap
    # ─────────────────────────────────────────
    'mi': [
        {'code': 'matematika_mi',           'name': 'Matematika',               'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_indonesia_mi',     'name': 'Bahasa Indonesia',         'bloomFocus': ['C1','C2','C3']},
        {'code': 'ppkn_mi',                 'name': 'PPKn',                     'bloomFocus': ['C1','C2','C3']},
        {'code': 'ipa_mi',                  'name': 'IPA',                      'bloomFocus': ['C1','C2','C3']},
        {'code': 'ips_mi',                  'name': 'IPS',                      'bloomFocus': ['C1','C2','C3']},
        {'code': 'sbdp_mi',                 'name': 'Seni Budaya & Prakarya',   'bloomFocus': ['C1','C2','C3']},
        {'code': 'pjok_mi',                 'name': 'PJOK',                     'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_inggris_mi',       'name': 'Bahasa Inggris',           'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_arab_mi',          'name': 'Bahasa Arab',              'bloomFocus': ['C1','C2','C3']},
        {'code': 'quran_hadis_mi',          'name': 'Al-Quran Hadis',           'bloomFocus': ['C1','C2','C3']},
        {'code': 'akidah_akhlak_mi',        'name': 'Akidah Akhlak',           'bloomFocus': ['C1','C2','C3']},
        {'code': 'fiqih_mi',                'name': 'Fiqih',                    'bloomFocus': ['C1','C2','C3']},
        {'code': 'ski_mi',                  'name': 'Sejarah Kebudayaan Islam (SKI)','bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_daerah_mi',        'name': 'Bahasa Daerah',            'bloomFocus': ['C1','C2','C3']},
    ],

    # ─────────────────────────────────────────
    # MTs (Madrasah Tsanawiyah) — seperti SMP + PAI lengkap
    # ─────────────────────────────────────────
    'mts': [
        {'code': 'matematika_mts',          'name': 'Matematika',               'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'bahasa_indonesia_mts',    'name': 'Bahasa Indonesia',         'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'bahasa_inggris_mts',      'name': 'Bahasa Inggris',           'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'ppkn_mts',                'name': 'PPKn',                     'bloomFocus': ['C2','C3','C4']},
        {'code': 'ipa_mts',                 'name': 'IPA',                      'bloomFocus': ['C2','C3','C4']},
        {'code': 'ips_mts',                 'name': 'IPS',                      'bloomFocus': ['C2','C3','C4']},
        {'code': 'seni_budaya_mts',         'name': 'Seni Budaya',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'pjok_mts',                'name': 'PJOK',                     'bloomFocus': ['C1','C2','C3']},
        {'code': 'prakarya_mts',            'name': 'Prakarya',                 'bloomFocus': ['C2','C3','C4']},
        {'code': 'informatika_mts',         'name': 'Informatika',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_arab_mts',         'name': 'Bahasa Arab',              'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'quran_hadis_mts',         'name': 'Al-Quran Hadis',           'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'akidah_akhlak_mts',       'name': 'Akidah Akhlak',           'bloomFocus': ['C2','C3','C4']},
        {'code': 'fiqih_mts',               'name': 'Fiqih',                    'bloomFocus': ['C2','C3','C4']},
        {'code': 'ski_mts',                 'name': 'Sejarah Kebudayaan Islam (SKI)','bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_daerah_mts',       'name': 'Bahasa Daerah',            'bloomFocus': ['C1','C2','C3']},
    ],

    # ─────────────────────────────────────────
    # MA (Madrasah Aliyah) — seperti SMA + PAI lengkap
    # ─────────────────────────────────────────
    'ma': [
        # Umum
        {'code': 'ppkn_ma',                 'name': 'PPKn',                     'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'bahasa_indonesia_ma',     'name': 'Bahasa Indonesia',         'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'matematika_wajib_ma',     'name': 'Matematika Wajib',         'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'sejarah_indonesia_ma',    'name': 'Sejarah Indonesia',        'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'bahasa_inggris_ma',       'name': 'Bahasa Inggris',           'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'seni_budaya_ma',          'name': 'Seni Budaya',              'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'pjok_ma',                 'name': 'PJOK',                     'bloomFocus': ['C2','C3','C4']},
        {'code': 'prakarya_ma',             'name': 'Prakarya & Kewirausahaan', 'bloomFocus': ['C3','C4','C5','C6']},
        # Peminatan MIPA
        {'code': 'biologi_ma',              'name': 'Biologi',                  'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'fisika_ma',               'name': 'Fisika',                   'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'kimia_ma',                'name': 'Kimia',                    'bloomFocus': ['C2','C3','C4','C5','C6']},
        {'code': 'matematika_peminatan_ma', 'name': 'Matematika Peminatan',     'bloomFocus': ['C3','C4','C5','C6']},
        # Peminatan IPS
        {'code': 'geografi_ma',             'name': 'Geografi',                 'bloomFocus': ['C3','C4','C5']},
        {'code': 'sosiologi_ma',            'name': 'Sosiologi',                'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'ekonomi_ma',              'name': 'Ekonomi',                  'bloomFocus': ['C3','C4','C5']},
        {'code': 'sejarah_peminatan_ma',    'name': 'Sejarah Peminatan',        'bloomFocus': ['C3','C4','C5','C6']},
        # Keagamaan Islam (khas MA)
        {'code': 'quran_hadis_ma',          'name': 'Al-Quran Hadis',           'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'akidah_akhlak_ma',        'name': 'Akidah Akhlak',           'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'fiqih_ma',                'name': 'Fiqih',                    'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'ski_ma',                  'name': 'Sejarah Kebudayaan Islam', 'bloomFocus': ['C3','C4','C5']},
        {'code': 'bahasa_arab_ma',          'name': 'Bahasa Arab',              'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'ilmu_tafsir_ma',          'name': 'Ilmu Tafsir',              'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'ilmu_hadis_ma',           'name': 'Ilmu Hadis',               'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'ilmu_kalam_ma',           'name': 'Ilmu Kalam',               'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'ilmu_fiqih_ma',           'name': 'Ushul Fiqih',              'bloomFocus': ['C4','C5','C6']},
    ],

    # ─────────────────────────────────────────
    # MAK (Madrasah Aliyah Kejuruan)
    # ─────────────────────────────────────────
    'mak': [
        {'code': 'ppkn_mak',                'name': 'PPKn',                     'bloomFocus': ['C3','C4','C5']},
        {'code': 'bahasa_indonesia_mak',    'name': 'Bahasa Indonesia',         'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'matematika_mak',          'name': 'Matematika',               'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'bahasa_inggris_mak',      'name': 'Bahasa Inggris',           'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'quran_hadis_mak',         'name': 'Al-Quran Hadis',           'bloomFocus': ['C2','C3','C4']},
        {'code': 'akidah_akhlak_mak',       'name': 'Akidah Akhlak',           'bloomFocus': ['C3','C4','C5']},
        {'code': 'fiqih_mak',               'name': 'Fiqih',                    'bloomFocus': ['C3','C4','C5']},
        {'code': 'bahasa_arab_mak',         'name': 'Bahasa Arab',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'kompetensi_keahlian_mak', 'name': 'Kompetensi Keahlian',     'bloomFocus': ['C3','C4','C5','C6']},
    ],

    # ─────────────────────────────────────────
    # Paket A/B/C (Kesetaraan)
    # ─────────────────────────────────────────
    'paket_a': [
        {'code': 'matematika_paketa',       'name': 'Matematika',               'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_indonesia_paketa', 'name': 'Bahasa Indonesia',         'bloomFocus': ['C1','C2','C3']},
        {'code': 'ipa_paketa',              'name': 'IPA',                      'bloomFocus': ['C1','C2','C3']},
        {'code': 'ips_paketa',              'name': 'IPS',                      'bloomFocus': ['C1','C2','C3']},
        {'code': 'ppkn_paketa',             'name': 'PPKn',                     'bloomFocus': ['C1','C2','C3']},
    ],
    'paket_b': [
        {'code': 'matematika_paketb',       'name': 'Matematika',               'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'bahasa_indonesia_paketb', 'name': 'Bahasa Indonesia',         'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'bahasa_inggris_paketb',   'name': 'Bahasa Inggris',           'bloomFocus': ['C1','C2','C3']},
        {'code': 'ipa_paketb',              'name': 'IPA',                      'bloomFocus': ['C2','C3','C4']},
        {'code': 'ips_paketb',              'name': 'IPS',                      'bloomFocus': ['C2','C3','C4']},
        {'code': 'ppkn_paketb',             'name': 'PPKn',                     'bloomFocus': ['C2','C3','C4']},
    ],
    'paket_c': [
        {'code': 'matematika_paketc',       'name': 'Matematika',               'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'bahasa_indonesia_paketc', 'name': 'Bahasa Indonesia',         'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'bahasa_inggris_paketc',   'name': 'Bahasa Inggris',           'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'ipa_paketc',              'name': 'IPA',                      'bloomFocus': ['C3','C4','C5']},
        {'code': 'ips_paketc',              'name': 'IPS',                      'bloomFocus': ['C3','C4','C5']},
        {'code': 'ppkn_paketc',             'name': 'PPKn',                     'bloomFocus': ['C3','C4','C5']},
        {'code': 'ekonomi_paketc',          'name': 'Ekonomi',                  'bloomFocus': ['C3','C4','C5']},
        {'code': 'sosiologi_paketc',        'name': 'Sosiologi',                'bloomFocus': ['C3','C4','C5']},
    ],

    # ─────────────────────────────────────────
    # SLB
    # ─────────────────────────────────────────
    'slb': [
        {'code': 'matematika_slb',          'name': 'Matematika Adaptif',       'bloomFocus': ['C1','C2','C3']},
        {'code': 'bahasa_indonesia_slb',    'name': 'Bahasa Indonesia Adaptif', 'bloomFocus': ['C1','C2','C3']},
        {'code': 'ppkn_slb',                'name': 'PPKn Adaptif',             'bloomFocus': ['C1','C2']},
        {'code': 'bina_diri_slb',           'name': 'Bina Diri (ADL)',          'bloomFocus': ['C1','C2','C3']},
        {'code': 'orientasi_mobilitas_slb', 'name': 'Orientasi & Mobilitas',    'bloomFocus': ['C1','C2','C3']},
        {'code': 'keterampilan_vokasi_slb', 'name': 'Keterampilan Vokasional',  'bloomFocus': ['C2','C3','C4']},
        {'code': 'seni_adaptif_slb',        'name': 'Seni Budaya Adaptif',      'bloomFocus': ['C1','C2','C3']},
        {'code': 'pjok_adaptif_slb',        'name': 'PJOK Adaptif',             'bloomFocus': ['C1','C2','C3']},
    ],

    # ─────────────────────────────────────────
    # SMPIT / SMAIT (Islam Terpadu)
    # ─────────────────────────────────────────
    'smpit': [
        {'code': 'matematika_smpit',        'name': 'Matematika',               'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_indonesia_smpit',  'name': 'Bahasa Indonesia',         'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_inggris_smpit',    'name': 'Bahasa Inggris',           'bloomFocus': ['C2','C3','C4']},
        {'code': 'ipa_smpit',               'name': 'IPA',                      'bloomFocus': ['C2','C3','C4']},
        {'code': 'ips_smpit',               'name': 'IPS',                      'bloomFocus': ['C2','C3','C4']},
        {'code': 'ppkn_smpit',              'name': 'PPKn',                     'bloomFocus': ['C2','C3','C4']},
        {'code': 'tahfidz_smpit',           'name': 'Tahfidz Al-Quran',         'bloomFocus': ['C1','C2','C3']},
        {'code': 'pai_terpadu_smpit',       'name': 'PAI Terpadu',              'bloomFocus': ['C2','C3','C4']},
        {'code': 'bahasa_arab_smpit',       'name': 'Bahasa Arab',              'bloomFocus': ['C1','C2','C3','C4']},
        {'code': 'fiqih_smpit',             'name': 'Fiqih',                    'bloomFocus': ['C2','C3','C4']},
        {'code': 'sirah_nabawiyah_smpit',   'name': 'Sirah Nabawiyah',          'bloomFocus': ['C2','C3','C4']},
    ],
    'smait': [
        {'code': 'matematika_smait',        'name': 'Matematika',               'bloomFocus': ['C3','C4','C5']},
        {'code': 'bahasa_indonesia_smait',  'name': 'Bahasa Indonesia',         'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'bahasa_inggris_smait',    'name': 'Bahasa Inggris',           'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'fisika_smait',            'name': 'Fisika',                   'bloomFocus': ['C3','C4','C5']},
        {'code': 'kimia_smait',             'name': 'Kimia',                    'bloomFocus': ['C3','C4','C5']},
        {'code': 'biologi_smait',           'name': 'Biologi',                  'bloomFocus': ['C3','C4','C5']},
        {'code': 'ekonomi_smait',           'name': 'Ekonomi',                  'bloomFocus': ['C3','C4','C5']},
        {'code': 'sosiologi_smait',         'name': 'Sosiologi',                'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'tahfidz_smait',           'name': 'Tahfidz Al-Quran',         'bloomFocus': ['C1','C2','C3']},
        {'code': 'pai_terpadu_smait',       'name': 'PAI Terpadu',              'bloomFocus': ['C3','C4','C5','C6']},
        {'code': 'bahasa_arab_smait',       'name': 'Bahasa Arab',              'bloomFocus': ['C2','C3','C4','C5']},
        {'code': 'fiqih_kontemporer_smait', 'name': 'Fiqih Kontemporer',        'bloomFocus': ['C4','C5','C6']},
        {'code': 'ppkn_smait',              'name': 'PPKn',                     'bloomFocus': ['C3','C4','C5']},
    ],
}

BLOOM_LEVELS = {
    'C1': {
        'label': 'C1 - Mengingat',
        'description': 'Mengambil pengetahuan dari memori jangka panjang',
        'focus': 'Recall facts, definitions, basic concepts',
        'verbs': [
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
        ],
    },
    'C2': {
        'label': 'C2 - Memahami',
        'description': 'Mengkonstruksi makna dari proses pembelajaran',
        'focus': 'Comprehend meaning, explain in own words',
        'verbs': [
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
    },
    'C3': {
        'label': 'C3 - Mengaplikasikan',
        'description': 'Menggunakan prosedur dalam situasi tertentu',
        'focus': 'Apply concepts/procedures in new situations',
        'verbs': [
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
    },
    'C4': {
        'label': 'C4 - Menganalisis',
        'description': 'Memecah materi menjadi bagian-bagian konstituen',
        'focus': 'Analyze relationships, differentiate components',
        'verbs': [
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
    },
    'C5': {
        'label': 'C5 - Mengevaluasi',
        'description': 'Membuat keputusan berdasarkan kriteria dan standar',
        'focus': 'Evaluate based on criteria, defend positions',
        'verbs': [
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
    },
    'C6': {
        'label': 'C6 - Mencipta',
        'description': 'Menyusun elemen-elemen menjadi kesatuan yang koheren',
        'focus': 'Create new solutions, compose original concepts',
        'verbs': [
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
    },
}

DIFFICULTY_MAP  = {'C1':'Rendah','C2':'Rendah','C3':'Sedang','C4':'Sedang','C5':'Tinggi','C6':'Tinggi'}
COMPLEXITY_MAP  = {'C1':'Sederhana','C2':'Sederhana','C3':'Menengah','C4':'Menengah','C5':'Kompleks','C6':'Kompleks'}