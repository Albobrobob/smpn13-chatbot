from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import numpy as np
import datetime
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

app = Flask(__name__)
# Kunci rahasia (Secret Key) WAJIB ada untuk mengaktifkan fitur session/memori di Flask
app.secret_key = "kunci_rahasia_smpn13_malang" 
CORS(app, supports_credentials=True) # Aktifkan kredensial agar session bisa terbaca lintas domain/frontend

# =====================================================================
# INISIALISASI NLP & KAMUS NORMALISASI KOMPREHENSIF
# =====================================================================
stemmer = StemmerFactory().create_stemmer()
stopword = StopWordRemoverFactory().create_stop_word_remover()

# =====================================================================
# KAMUS NORMALISASI SINGKATAN & SLANG WORDS
# =====================================================================
kamus_singkatan = {
    # --- Kontak & Informasi ---
    "no": "nomor",
    "nmr": "nomor",
    "tlp": "telepon",
    "telp": "telepon",
    "telepon": "telepon",
    "hp": "handphone",
    "wa": "whatsapp",
    "info": "informasi",
    "infonya": "informasi",
    
    # --- Kata Tanya & Penunjuk Waktu ---
    "gimana": "bagaimana",
    "bgmn": "bagaimana",
    "bgaimana": "bagaimana",
    "kapan": "kapan",
    "kpn": "kapan",
    "dimana": "di mana",
    "dmn": "di mana",
    "tgl": "tanggal",
    "bln": "bulan",
    "thn": "tahun",
    "jam": "jam",
    "jm": "jam",
    
    # --- Kata Depan, Sambung & Keterangan ---
    "dr": "dari",
    "dng": "dengan",
    "dgn": "dengan",
    "klo": "kalau",
    "kalo": "kalau",
    "kl": "kalau",
    "utk": "untuk",
    "yg": "yang",
    "sm": "sama",
    "almt": "alamat",
    "spt": "seperti",
    "krn": "karena",
    "bwt": "buat",
    
    # --- Administrasi Sekolah & PPDB ---
    "ppdb": "ppdb",
    "syarat": "persyaratan",
    "syrth": "persyaratan",
    "daftar": "pendaftaran",
    "daftarnya": "pendaftaran",
    "biaya": "biaya",
    "bayar": "pembayaran",
    "byr": "pembayaran",
    "jadual": "jadwal",
    "jdwl": "jadwal",
    "sklh": "sekolah",
    "sch": "sekolah",
    "tu": "tata usaha",
    
    # --- Kata Kerja & Respons Umum ---
    "dpt": "dapat",
    "bisa": "bisa",
    "bs": "bisa",
    "ada": "ada",
    "ad": "ada",
    "tau": "tahu",
    "th": "tahu",
    "mw": "mau",
    "mo": "mau",
    "nyari": "cari",
    "nanya": "tanya",
    "tny": "tanya",
    "pake": "pakai",
    "pk": "pakai",
    
    # --- Istilah Spesifik Instansi & Fasilitas ---
    "smp": "smp",
    "smpn": "smpn",
    "ngalas": "ngalas",
    "mgl": "malang",
    "mlg": "malang",
    "fasilitas": "fasilitas",
    "fslts": "fasilitas",
    "ekstra": "ekstrakurikuler",
    "ekskul": "ekstrakurikuler"
}

# Daftar entitas konteks utama yang ingin dilacak memorinya
KONTEKS_UTAMA = ["ppdb", "pendaftaran", "seragam", "tata usaha", "tu", "ekstrakurikuler", "ekskul", "fasilitas", "kantin", "makan"]

def preprocess_text(text):
    text = text.lower()
    words = text.split()
    normalized_words = [kamus_singkatan[word] if word in kamus_singkatan else word for word in words]
    text = " ".join(normalized_words)
    text = stopword.remove(text)
    text = stemmer.stem(text)
    return text

# =====================================================================
# LOAD DATASET (HANYA SATU KALI)
# =====================================================================
try:
    with open("dataset.txt", "r", encoding="utf-8") as f:
        dataset_lines = [line.strip().split("|") for line in f.readlines() if "|" in line]
        questions = [l[0] for l in dataset_lines]
        answers = [l[1] for l in dataset_lines]
except FileNotFoundError:
    questions = ["tes"]
    answers = ["Dataset tidak ditemukan."]

processed_questions = [preprocess_text(q) for q in questions]
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(processed_questions)

# =====================================================================
# ROUTE API WITH CONTEXT AWARE & FALLBACK CONTACT
# =====================================================================
@app.route("/chat", methods=["POST"])
def chat():
    user_data = request.get_json()
    user_question = user_data.get("question", "")

    if not user_question:
        return jsonify({"answer": "Mohon ketik pertanyaan Anda."})

    # 1. Bersihkan kueri saat ini
    cleaned_query = preprocess_text(user_question)
    
    # 2. Logika Context-Aware: Cek berdasarkan INPUT ASLI USER (LOWERCASE)
    last_context = session.get('last_context', None)
    user_question_lower = user_question.lower()
    
    input_mengandung_konteks = any(k in user_question_lower for k in KONTEKS_UTAMA) or \
                               any(k in cleaned_query for k in KONTEKS_UTAMA) or \
                               "kantin" in user_question_lower or \
                               "makan" in user_question_lower

    if last_context and not input_mengandung_konteks:
        cleaned_query = f"{last_context} {cleaned_query}"
        print(f"DEBUG CONTEXT: Kueri disuntik menjadi '{cleaned_query}'")

    # 3. Transformasi ke Vektor TF-IDF dan Hitung Cosine Similarity
    user_tfidf = vectorizer.transform([cleaned_query])
    cosine_similarities = cosine_similarity(user_tfidf, tfidf_matrix)
    most_similar_index = np.argmax(cosine_similarities)
    highest_similarity = cosine_similarities[0][most_similar_index]

    print(f"DEBUG: Input Asli: '{user_question}' | Skor Cosine: {highest_similarity:.4f}")

    # =====================================================================
    # PENANGANAN FALLBACK RESPONSE (JIKA SKOR < THRESHOLD 0.15)
    # =====================================================================
    if highest_similarity < 0.15: 
        # Tetap catat log pertanyaan yang belum terjawab
        log_path = os.path.join(os.getcwd(), "pertanyaan_tidak_dijawab.txt")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now()} - {user_question}\n")
        
        # Respon otomatis dengan link HTML yang BISA DI-KLIK (Clickable Links)
        best_answer = (
            "Maaf, informasi tersebut belum tersedia di sistem otomatis kami.<br><br>"
            "Untuk bantuan lebih lanjut, Anda dapat menghubungi staf / PIC Tata Usaha SMPN 13 Malang melalui:<br>"
            "• <b>Telepon:</b> <a href='tel:0341552864' style='color: #0056b3; text-decoration: underline;'>(0341) 552864</a><br>"
            "• <b>Fax:</b> <a href='tel:0341577018' style='color: #0056b3; text-decoration: underline;'>(0341) 577018</a><br>"
            "• <b>Email Resmi:</b><br>"
            "  - <a href='mailto:smpn13malang@gmail.com' style='color: #0056b3; text-decoration: underline;'>smpn13malang@gmail.com</a><br>"
            "  - <a href='mailto:info@smpngalasmalang.sch.id' style='color: #0056b3; text-decoration: underline;'>info@smpngalasmalang.sch.id</a>"
        )
    else:
        best_answer = answers[most_similar_index]
        
        # 4. Simpan Konteks Baru dari input asli atau input bersih
        for konteks in KONTEKS_UTAMA:
            if konteks in user_question_lower or konteks in cleaned_query:
                session['last_context'] = konteks
                print(f"DEBUG CONTEXT: Menyimpan memori topik baru -> '{konteks}'")
                break

    return jsonify({"answer": best_answer})

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)