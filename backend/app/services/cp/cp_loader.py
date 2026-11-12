"""
backend/app/services/cp/cp_loader.py
Query Capaian Pembelajaran dari database JSON
"""
import json
import os
from typing import Optional, Dict, Any, List
from functools import lru_cache

# Path ke database CP
CP_DB_PATH = os.path.join(os.path.dirname(__file__), "../../../data/cp_database.json")

# Mapping kelas → fase
KELAS_TO_FASE = {
    "1": "A", "2": "A",
    "3": "B", "4": "B",
    "5": "C", "6": "C",
    "7": "D", "8": "D", "9": "D",
    "10": "E",
    "11": "F", "12": "F",
    "paud": "FONDASI", "tk": "FONDASI",
}

# Mapping jenjang ke fase default
JENJANG_TO_FASE = {
    "paud": "FONDASI",
    "sd": ["A", "B", "C"],
    "smp": ["D"],
    "sma": ["E", "F"],
    "smk": ["E", "F"],
}

# Alias mapel untuk lookup fleksibel
MAPEL_ALIASES = {
    # Bahasa Indonesia
    "bahasa indonesia": "bind",
    "b. indonesia": "bind",
    "bind": "bind",
    "bahasa_indonesia": "bind",
    # Matematika
    "matematika": "mat",
    "math": "mat",
    "mat": "mat",
    # IPA
    "ipa": "ipa",
    "ilmu pengetahuan alam": "ipa",
    "sains": "ipa",
    # IPAS (SD)
    "ipas": "ipas",
    "ilmu pengetahuan alam dan sosial": "ipas",
    # IPS
    "ips": "ips",
    "ilmu pengetahuan sosial": "ips",
    # Bahasa Inggris
    "bahasa inggris": "bing",
    "b. inggris": "bing",
    "english": "bing",
    "bing": "bing",
    # PKn / P. Pancasila
    "pendidikan pancasila": "ppancasila",
    "pkn": "ppancasila",
    "ppkn": "ppancasila",
    "pancasila": "ppancasila",
    # PAI
    "pai": "pai",
    "pendidikan agama islam": "pai",
    "agama islam": "pai",
    # Fisika
    "fisika": "fisika",
    "physics": "fisika",
    # Kimia
    "kimia": "kimia",
    "chemistry": "kimia",
    # Biologi
    "biologi": "biologi",
    "biology": "biologi",
    # Sejarah
    "sejarah": "sejarah",
    "history": "sejarah",
    # Geografi
    "geografi": "geografi",
    "geography": "geografi",
    # Ekonomi
    "ekonomi": "ekonomi",
    "economics": "ekonomi",
    # Sosiologi
    "sosiologi": "sosiologi",
    # Informatika
    "informatika": "informatika",
    "tik": "informatika",
    # PJOK
    "pjok": "pjok",
    "pendidikan jasmani": "pjok",
    "penjas": "pjok",
    # Seni
    "seni musik": "seni_musik",
    "seni rupa": "seni_rupa",
    "seni tari": "seni_tari",
    "seni teater": "seni_teater",
    "seni budaya": "seni_musik",
    # Prakarya
    "prakarya": "prakarya_kerajinan",
    "prakarya kerajinan": "prakarya_kerajinan",
    # Bahasa Arab
    "bahasa arab": "barab",
    "b. arab": "barab",
    # B. Asing lainnya
    "bahasa jepang": "bjepang",
    "bahasa jerman": "bjerman",
    "bahasa prancis": "bprancis",
    "bahasa mandarin": "bmandarin",
    "bahasa korea": "bkorea",
    # Koding & KA
    "koding": "kka",
    "kecerdasan artifisial": "kka",
    "ai": "kka",
}


@lru_cache(maxsize=1)
def _load_database() -> Dict[str, Any]:
    """Load database CP sekali, cache di memory"""
    paths_to_try = [
        CP_DB_PATH,
        os.path.join(os.path.dirname(__file__), "cp_database.json"),
        "/home/claude/cp_database.json",
        os.path.join(os.getcwd(), "cp_database.json"),
    ]
    for path in paths_to_try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError(f"cp_database.json tidak ditemukan")


def resolve_mapel_kode(mapel_input: str) -> Optional[str]:
    """Resolve nama mapel ke kode database"""
    normalized = mapel_input.lower().strip()
    # Direct lookup
    if normalized in MAPEL_ALIASES:
        return MAPEL_ALIASES[normalized]
    # Partial match
    for alias, kode in MAPEL_ALIASES.items():
        if alias in normalized or normalized in alias:
            return kode
    return None


def resolve_fase(kelas: Optional[str] = None, jenjang: Optional[str] = None) -> Optional[str]:
    """Resolve fase dari kelas atau jenjang"""
    if kelas:
        k = str(kelas).strip().lower()
        if k in KELAS_TO_FASE:
            return KELAS_TO_FASE[k]
    if jenjang:
        j = jenjang.lower().strip()
        fases = JENJANG_TO_FASE.get(j, [])
        if isinstance(fases, list) and fases:
            return fases[0]
        elif isinstance(fases, str):
            return fases
    return None


def get_cp_context(
    mapel: str,
    kelas: Optional[str] = None,
    jenjang: Optional[str] = None,
    fase: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Ambil context CP untuk review soal.
    Returns dict dengan cp_text (siap inject ke prompt) dan metadata.
    """
    try:
        db = _load_database()
    except FileNotFoundError as e:
        return {"found": False, "error": str(e), "cp_text": "", "mapel_info": {}}

    # 1. Resolve mapel kode
    mapel_kode = resolve_mapel_kode(mapel)
    if not mapel_kode or mapel_kode not in db["mapel"]:
        # Fallback: cari yang paling mirip
        mapel_kode = _fuzzy_find_mapel(mapel, db["mapel"])
        if not mapel_kode:
            return {
                "found": False,
                "error": f"Mapel '{mapel}' tidak ditemukan di database CP",
                "cp_text": _get_generic_snp_text(),
                "mapel_info": {},
            }

    mapel_data = db["mapel"][mapel_kode]

    # 2. Resolve fase
    if not fase:
        fase = resolve_fase(kelas, jenjang)

    # 3. Ambil data fase
    if fase and fase in mapel_data["fase"]:
        fase_data = mapel_data["fase"][fase]
    else:
        # Fallback: ambil fase pertama yang tersedia
        available_fases = list(mapel_data["fase"].keys())
        if available_fases:
            fase = available_fases[0]
            fase_data = mapel_data["fase"][fase]
        else:
            return {
                "found": False,
                "error": f"Tidak ada data fase untuk {mapel_data['singkat']}",
                "cp_text": _get_generic_snp_text(),
                "mapel_info": mapel_data,
            }

    # 4. Format CP text untuk prompt
    cp_text = _format_cp_for_prompt(mapel_data, fase_data, kelas)

    return {
        "found": True,
        "mapel_kode": mapel_kode,
        "mapel_nama": mapel_data["nama"],
        "mapel_singkat": mapel_data["singkat"],
        "fase": fase,
        "fase_label": fase_data.get("label", f"Fase {fase}"),
        "jenjang": fase_data.get("jenjang", ""),
        "kelas": fase_data.get("kelas", []),
        "cp_text": cp_text,
        "cp_inti": fase_data.get("cp_inti", ""),
        "elemen": fase_data.get("elemen", []),
        "mapel_info": {
            "nama": mapel_data["nama"],
            "singkat": mapel_data["singkat"],
            "rasional": mapel_data.get("rasional", "")[:300],
        },
    }


def _format_cp_for_prompt(mapel_data: Dict, fase_data: Dict, kelas: Optional[str]) -> str:
    """Format CP sebagai teks ringkas untuk inject ke prompt LLM"""
    lines = [
        f"=== CAPAIAN PEMBELAJARAN RESMI (BSKAP No. 046/H/KR/2025) ===",
        f"Mata Pelajaran : {mapel_data['nama']}",
        f"Fase           : {fase_data.get('label', '')}",
    ]

    if kelas:
        lines.append(f"Kelas          : {kelas}")

    lines.append("")
    lines.append("CAPAIAN PEMBELAJARAN YANG HARUS DICAPAI SISWA:")
    lines.append(fase_data.get("cp_inti", "")[:1200])

    elemen = fase_data.get("elemen", [])
    if elemen:
        lines.append("")
        lines.append("ELEMEN KOMPETENSI:")
        for i, el in enumerate(elemen[:6], 1):
            lines.append(f"{i}. {el[:180]}")

    rasional = mapel_data.get("rasional", "")
    if rasional:
        lines.append("")
        lines.append(f"TUJUAN MAPEL: {rasional[:300]}")

    lines.append("=" * 50)
    return "\n".join(lines)


def _fuzzy_find_mapel(query: str, mapel_dict: Dict) -> Optional[str]:
    """Cari mapel dengan partial string matching"""
    query_lower = query.lower()
    for kode, data in mapel_dict.items():
        nama_lower = data.get("nama", "").lower()
        singkat_lower = data.get("singkat", "").lower()
        if query_lower in nama_lower or query_lower in singkat_lower:
            return kode
        # Cek kata pertama
        first_word = query_lower.split()[0] if query_lower.split() else ""
        if first_word and len(first_word) > 3 and first_word in nama_lower:
            return kode
    return None


def _get_generic_snp_text() -> str:
    """Fallback: teks SNP generik jika CP tidak ditemukan"""
    return """=== STANDAR NASIONAL PENDIDIKAN (REFERENSI UMUM) ===
Berdasarkan Permendikbud No. 23 Tahun 2016 tentang Standar Penilaian Pendidikan:
1. Soal harus mengukur kompetensi sesuai kurikulum yang berlaku
2. Soal harus sesuai dengan level kognitif yang ditargetkan (Taksonomi Bloom)
3. Soal menggunakan bahasa Indonesia yang baik dan benar sesuai PUEBI
4. Soal tidak mengandung bias SARA, gender, atau sosial-ekonomi
5. Soal memiliki konstruksi yang jelas dan tidak ambigu
=== CATATAN: Mapel tidak ditemukan dalam database CP, menggunakan SNP umum ==="""


def get_all_mapel_list() -> List[Dict]:
    """Ambil daftar semua mapel yang tersedia"""
    try:
        db = _load_database()
        result = []
        for kode, data in db["mapel"].items():
            result.append({
                "kode": kode,
                "nama": data["nama"],
                "singkat": data["singkat"],
                "fase_tersedia": list(data["fase"].keys()),
            })
        return sorted(result, key=lambda x: x["nama"])
    except Exception:
        return []


def get_fase_for_kelas(kelas: str, jenjang: str = "") -> str:
    """Helper: dapatkan fase dari kelas"""
    return resolve_fase(kelas, jenjang) or "D"