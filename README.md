# Chatbot Layanan Informasi Sekolah SMP Negeri 13 Malang

Repository ini berisi kode program lengkap untuk sistem **Chatbot Layanan Informasi Sekolah SMP Negeri 13 Malang** berbasis Web (*Floating Chat Widget*), yang dirancang untuk mengotomatisasi penanganan *Frequently Asked Questions* (FAQ) bagi siswa, wali murid, dan masyarakat umum secara *real-time* 24/7.

---

## Fitur Utama
* **Floating Chat Widget:** Antarmuka obrolan interaktif yang disematkan di sudut kanan bawah halaman web sekolah dengan mekanisme komunikasi asinkron (*zero-reload page*).
* **NLP Preprocessing & Slang Normalization:** Dilengkapi modul normalisasi kata tidak baku/singkatan otomatis (misal: *"klo"*, *"dftr"*) serta *stopword removal* dan *stemming* menggunakan pustaka Sastrawi.
* **Context-Aware State Management:** Menggunakan *Flask Session* untuk melacak memori topik percakapan terakhir (*context tracking*), sehingga mampu menangani pertanyaan lanjutan yang singkat atau ambigu.
* **TF-IDF & Cosine Similarity Matching:** Model pencocokan teks cerdas berbasis *Term Frequency-Inverse Document Frequency* dan jarak sudut kosinus dengan batas ambang (*threshold*) $0.15$ untuk memastikan akurasi jawaban.
## Panduan Penggunaan Lokal (Tanpa Docker)

1. **Clone repository ini:**
   ```bash
   git clone [https://github.com/Albobrobob/smpn13-chatbot.git](https://github.com/Albobrobob/smpn13-chatbot.git)
   cd smpn13-chatbot
---

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

python app.py

## Struktur Direktori Repository
```text
smpn13-chatbot/
│
├── static/
│   ├── css/          # Styling antarmuka floating chat widget
│   └── js/           # Skrip asinkron Fetch API komunikasi chatbot
├── templates/
│   └── index.html    # Halaman utama portal web sekolah & widget
├── dataset.txt       # Basis pengetahuan (FAQ database sekolah)
├── app.py            # Logika utama Flask, NLP, dan Cosine Similarity
├── requirements.txt  # Daftar pustaka/dependensi Python
├── Dockerfile        # Konfigurasi containerisasi Docker
└── README.md         # Dokumentasi proyek

    
