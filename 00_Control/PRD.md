\# THESIS COPILOT

\## Product Requirements Document (PRD)



\*\*Versi:\*\* 1.1  

\*\*Status:\*\* Draft for Architecture \& Requirements Review  

\*\*Tanggal:\*\* 26 November 2026  

\*\*Product Owner:\*\* Researcher / Solo Builder  

\*\*Development Model:\*\* Human-led, AI-assisted development  

\*\*Primary Development Environment:\*\* Windows 11, local-first  

\*\*Dokumen terkait:\*\* `ARCHITECTURE.md`, `DATA\_CONTRACTS.md`, `CLI\_REFERENCE.md`, `IMPLEMENTATION\_STATUS.md`, `QUALITY\_GATES.md`



\---



\# 1. Executive Summary



\## 1.1 Product Overview



Thesis Copilot adalah sistem pendamping penelitian akademik berbasis local-first yang membantu peneliti mengelola literatur, mengekstrak informasi dari sumber ilmiah, mengorganisasi evidence, menyusun sintesis, dan mengembangkan naskah skripsi secara bertahap.



Sistem menggabungkan pemrosesan dokumen lokal berbasis Python dengan reasoning layer berbasis AI coding agent. Pemrosesan mekanis dilakukan secara deterministik untuk mengurangi penggunaan token dan menjaga konsistensi data, sedangkan tugas analitis dan penulisan memanfaatkan kemampuan reasoning model AI.



Thesis Copilot tidak dimaksudkan untuk menggantikan proses berpikir atau verifikasi akademik peneliti. Sistem bertindak sebagai research assistant yang mempercepat pekerjaan repetitif, menjaga keterlacakan sumber, dan membantu menghasilkan naskah yang dapat dipertanggungjawabkan.



\## 1.2 Product Vision



Membangun lingkungan kerja penelitian yang memungkinkan peneliti mengubah kumpulan literatur ilmiah menjadi pengetahuan terstruktur dan naskah akademik yang memiliki keterlacakan evidence.



Prinsip utamanya:



1\. Evidence sebelum interpretasi.

2\. Traceability sebelum otomatisasi.

3\. Deterministic processing sebelum LLM reasoning.

4\. Human verification untuk keputusan akademik penting.

5\. Context efficiency tanpa mengorbankan kualitas penelitian.



\## 1.3 Problem Statement



Proses penelitian skripsi melibatkan sejumlah pekerjaan yang saling berkaitan, tetapi sering dikerjakan menggunakan alat dan dokumen yang terpisah.



Masalah utama yang ingin diselesaikan:



\- Informasi bibliografi dan isi PDF harus diperiksa secara manual.

\- Pencarian temuan tertentu di banyak dokumen memerlukan waktu.

\- Evidence, interpretasi, dan referensi sering tersebar di berbagai catatan.

\- Peneliti perlu membuka kembali dokumen sumber untuk memverifikasi klaim.

\- Penyusunan literature review membutuhkan sintesis lintas sumber, bukan sekadar ringkasan artikel satu per satu.

\- Penulisan naskah berulang kali membutuhkan konteks literatur yang sama, sehingga penggunaan AI dapat menjadi boros token.

\- Sitasi dan bibliografi berisiko tidak konsisten jika tidak dikelola secara terstruktur.



\## 1.4 Product Objectives



Thesis Copilot harus:



1\. Mengotomatisasi pekerjaan mekanis dalam pengolahan literatur.

2\. Membuat corpus penelitian dapat dicari dan ditelusuri.

3\. Menyediakan evidence store yang memisahkan temuan sumber dari interpretasi peneliti.

4\. Membantu sintesis literatur berdasarkan evidence yang relevan.

5\. Mendukung penyusunan skripsi secara bertahap dan terstruktur.

6\. Meminimalkan penggunaan token melalui context selection dan deterministic processing.

7\. Mempertahankan integritas sitasi dan sumber akademik.



\---



\# 2. Target User \& Primary Jobs



\## 2.1 Primary User



Peneliti individu atau mahasiswa yang sedang menyusun skripsi dan menggunakan kumpulan literatur ilmiah digital sebagai dasar penelitian.



Sistem dirancang untuk penggunaan individu terlebih dahulu. Multi-user collaboration bukan sasaran MVP.



\## 2.2 Primary Jobs to Be Done



\*\*Job 1: Mengelola literatur\*\*



Ketika mengumpulkan banyak artikel ilmiah, peneliti ingin mengorganisasi dokumen dan metadata secara konsisten agar sumber dapat ditemukan kembali.



\*\*Job 2: Menemukan evidence\*\*



Ketika menulis suatu bagian penelitian, peneliti ingin menemukan temuan, metode, data, dan keterbatasan dari literatur yang relevan tanpa membaca ulang seluruh dokumen.



\*\*Job 3: Menyusun sintesis\*\*



Ketika membangun argumentasi akademik, peneliti ingin membandingkan temuan dari beberapa sumber dan mengidentifikasi kesamaan, perbedaan, serta research gap.



\*\*Job 4: Menulis naskah\*\*



Ketika menyusun bab skripsi, peneliti ingin menggunakan evidence yang sudah dikurasi untuk membangun paragraf akademik yang koheren dan memiliki dukungan sumber.



\*\*Job 5: Memverifikasi naskah\*\*



Sebelum naskah digunakan atau diserahkan, peneliti ingin memastikan klaim, kutipan, sitasi, dan bibliografi dapat ditelusuri kembali ke sumbernya.



\---



\# 3. Product Scope



\## 3.1 MVP Scope



MVP difokuskan pada fondasi literature processing dan evidence management. Sistem tidak harus memiliki antarmuka grafis lengkap untuk dianggap berhasil pada tahap ini.



\### P0 — Core Literature Processing



\- PDF profiling dan identifikasi dokumen.

\- Pembuatan identitas sumber yang konsisten.

\- Pemeriksaan integritas file.

\- Ekstraksi metadata bibliografi.

\- Pemisahan metadata kandidat dan metadata terverifikasi.

\- Ekstraksi teks per halaman.

\- Pencatatan status pemrosesan dokumen.

\- Penyimpanan hasil ekstraksi secara lokal.



\### P0 — Evidence \& Retrieval Foundation



\- Local full-text search.

\- Retrieval berdasarkan query.

\- Penyajian hasil pencarian dengan identitas sumber dan nomor halaman.

\- Pengambilan kembali teks halaman tertentu.

\- Evidence record dengan identitas unik.

\- Pemisahan teks asli, kutipan, parafrasa, dan interpretasi.

\- Status verifikasi evidence.



\### P1 — Research Synthesis



\- Literature matrix.

\- Pengelompokan artikel berdasarkan topik dan aspek penelitian.

\- Perbandingan metode, hasil, dan keterbatasan.

\- Identifikasi pola dan kontradiksi antarpublikasi.

\- Penyusunan research gap berdasarkan bukti.

\- Pembuatan research notes yang terhubung dengan sumber.



\### P1 — Thesis Drafting Assistance



\- Penyusunan outline skripsi.

\- Pengembangan Bab I, Bab II, dan Bab III secara bertahap.

\- Sintesis evidence menjadi draft paragraf.

\- Pemeriksaan konsistensi argumentasi.

\- Pemeriksaan keterlacakan klaim terhadap evidence.

\- Pemisahan temuan sumber dari interpretasi peneliti.



\### P2 — Document Production



\- Integrasi bibliografi.

\- Citation style formatting.

\- Ekspor naskah ke DOCX.

\- Penyesuaian format terhadap pedoman kampus.

\- Otomatisasi heading, numbering, tabel, gambar, dan daftar pustaka.



Fitur P2 baru dapat diselesaikan setelah pedoman penulisan, citation style, dan template dokumen ditetapkan.



\## 3.2 Out of Scope



Hal-hal berikut tidak menjadi target MVP:



\- Menggantikan Zotero sebagai reference manager secara penuh.

\- Menghasilkan skripsi secara otomatis tanpa keterlibatan peneliti.

\- Menjamin kebenaran ilmiah suatu artikel hanya berdasarkan hasil ekstraksi.

\- Melakukan seluruh OCR secara otomatis untuk semua halaman.

\- Menjalankan model bahasa lokal berukuran besar sebagai komponen wajib.

\- Membangun sistem multi-user dan kolaborasi daring.

\- Menyediakan UI dashboard lengkap sebelum fondasi data dan retrieval stabil.

\- Mengintegrasikan seluruh layanan bibliografi eksternal sejak awal.

\- Menghasilkan klaim akademik tanpa evidence yang dapat ditelusuri.



\---



\# 4. Product Principles \& Quality Guardrails



\## 4.1 Evidence Integrity



Setiap klaim substantif yang dihasilkan dari literatur harus dapat ditelusuri ke sumber yang digunakan.



Sistem tidak boleh mengarang:



\- Judul artikel.

\- Nama penulis.

\- Tahun publikasi.

\- DOI.

\- Kutipan langsung.

\- Nomor halaman.

\- Hasil penelitian.

\- Temuan atau kesimpulan yang tidak didukung sumber.



Informasi bibliografi yang belum diverifikasi harus tetap berstatus kandidat.



\## 4.2 Separation of Evidence and Interpretation



Sistem harus membedakan:



1\. \*\*Source Content:\*\* teks yang benar-benar terdapat dalam dokumen sumber.

2\. \*\*Extracted Finding:\*\* temuan yang diidentifikasi dari dokumen.

3\. \*\*Researcher Interpretation:\*\* penafsiran terhadap temuan.

4\. \*\*AI-generated Synthesis:\*\* sintesis yang dibuat berdasarkan beberapa evidence.

5\. \*\*Verified Claim:\*\* klaim yang telah diperiksa dan disetujui peneliti.



Interpretasi AI tidak boleh disimpan atau ditampilkan seolah-olah merupakan kutipan atau temuan eksplisit dari artikel.



\## 4.3 Human-in-the-Loop



Keputusan akademik yang bersifat substantif tetap berada di tangan peneliti.



Human verification diwajibkan untuk:



\- Metadata bibliografi yang akan digunakan dalam naskah final.

\- Kutipan langsung.

\- Interpretasi yang memengaruhi argumentasi penelitian.

\- Klaim yang berpotensi mengubah kesimpulan penelitian.

\- Sitasi dan bibliografi final.



\## 4.4 Token Efficiency



Sistem harus menggunakan LLM hanya ketika tugas membutuhkan reasoning.



Pekerjaan mekanis seperti ekstraksi teks, hashing, metadata profiling, filtering, dan pencarian harus ditangani oleh komponen lokal apabila memungkinkan.



LLM harus menerima konteks yang relevan, bukan seluruh corpus secara default.



\## 4.5 Local-First \& Data Preservation



\- PDF asli tidak boleh dimodifikasi oleh pipeline.

\- Hasil pemrosesan harus disimpan secara lokal.

\- Pemrosesan harus dapat dilanjutkan tanpa mengulang seluruh corpus.

\- Perubahan pada data sumber harus dapat dideteksi.

\- Struktur data harus memungkinkan backup dan pemulihan.



\---



\# 5. Functional Requirements



\## FR-01 — PDF Source Management



Sistem harus dapat mengidentifikasi dan mengelola PDF sebagai sumber penelitian.



Acceptance Criteria:



\- Setiap dokumen memiliki `source\_id` yang unik dan stabil.

\- Sistem menyimpan nama file asli.

\- Sistem mencatat checksum dokumen.

\- Sistem mencatat jumlah halaman.

\- File asli tidak dimodifikasi.

\- Dokumen yang gagal diproses tetap tercatat dengan status kegagalan.



\## FR-02 — PDF Profiling



Sistem harus dapat mengevaluasi kondisi dokumen sebelum pemrosesan lanjutan.



Acceptance Criteria:



\- Sistem mengidentifikasi file yang valid dan tidak valid.

\- Sistem mencatat jumlah halaman.

\- Sistem mencatat karakteristik dasar ekstraksi.

\- Sistem dapat menandai dokumen atau halaman yang memerlukan perhatian khusus.

\- Hasil profiling dapat digunakan kembali tanpa membaca ulang seluruh dokumen apabila file tidak berubah.



\## FR-03 — Metadata Extraction



Sistem harus mengekstrak informasi bibliografi yang tersedia.



Metadata minimum yang dikelola:



\- Title.

\- Authors.

\- Publication year.

\- Journal atau publication venue.

\- DOI.

\- Source filename.

\- Metadata verification status.



Acceptance Criteria:



\- Metadata hasil ekstraksi tidak otomatis dianggap benar.

\- Data yang tidak ditemukan ditandai sebagai unavailable atau unknown.

\- Metadata kandidat dan metadata terverifikasi dapat dibedakan.

\- Setiap perubahan status verifikasi dapat dicatat.



\## FR-04 — Text Extraction



Sistem harus mengekstrak teks PDF dengan granularitas halaman.



Acceptance Criteria:



\- Teks disimpan dengan identitas sumber.

\- Nomor halaman sumber dipertahankan.

\- Halaman kosong dan halaman dengan hasil ekstraksi tidak memadai dapat diidentifikasi.

\- Teks hasil ekstraksi dapat dipanggil kembali berdasarkan sumber dan halaman.

\- Status ekstraksi disimpan untuk setiap dokumen dan, jika diperlukan, setiap halaman.



\## FR-05 — Selective OCR



Sistem harus menyediakan OCR untuk halaman yang tidak dapat dibaca dengan ekstraksi teks normal.



Acceptance Criteria:



\- OCR tidak dijalankan secara default terhadap seluruh corpus.

\- Sistem dapat mengidentifikasi kandidat halaman yang memerlukan OCR.

\- Hasil OCR ditandai sebagai hasil pengenalan mesin.

\- Hasil OCR tidak secara otomatis dianggap sebagai kutipan terverifikasi.

\- Kegagalan OCR tidak menghentikan pemrosesan seluruh corpus.

\- OCR dapat dijalankan secara bertahap dengan pembatasan penggunaan sumber daya.



Metode identifikasi halaman tidak boleh bergantung pada satu ambang jumlah karakter saja.



\## FR-06 — Local Search \& Retrieval



Sistem harus menyediakan pencarian lokal terhadap teks dan metadata dokumen.



Acceptance Criteria:



\- Pengguna dapat mencari kata atau frasa.

\- Hasil pencarian menyertakan `source\_id`.

\- Hasil pencarian menyertakan nomor halaman.

\- Pengguna dapat memperoleh konteks teks dari hasil pencarian.

\- Hasil pencarian dapat dibatasi dengan filter yang relevan.

\- Data sumber yang berubah dapat diidentifikasi agar indeks tidak menggunakan versi lama.



SQLite FTS5 ditetapkan sebagai kandidat teknologi utama untuk full-text search, dengan pemeriksaan dukungan pada lingkungan instalasi sebelum ditetapkan sebagai implementasi final.



\## FR-07 — Evidence Management



Sistem harus menyediakan penyimpanan evidence yang terstruktur.



Evidence minimum mencakup:



\- `evidence\_id`.

\- `source\_id`.

\- Lokasi halaman.

\- Jenis evidence.

\- Konten sumber atau hasil ekstraksi.

\- Interpretasi peneliti, jika ada.

\- Verification status.

\- Waktu pembuatan atau pembaruan.



Jenis evidence dapat mencakup:



\- Direct quotation.

\- Numerical finding.

\- Methodology.

\- Research result.

\- Limitation.

\- Research gap.

\- Supporting statement.



Acceptance Criteria:



\- Setiap evidence dapat ditelusuri ke dokumen sumber.

\- Konten sumber dipisahkan dari interpretasi.

\- Evidence yang belum diperiksa tidak ditandai verified.

\- Evidence dapat ditemukan kembali berdasarkan sumber, jenis, dan kata kunci.

\- Pengubahan atau penghapusan evidence tidak menghilangkan dokumen sumber aslinya.



\## FR-08 — Literature Matrix



Sistem harus membantu menyusun matriks literatur berdasarkan informasi yang sudah diekstrak dan dikurasi.



Aspek yang dapat dikelola:



\- Author dan year.

\- Research objective.

\- Research method.

\- Variables atau research focus.

\- Data dan sample.

\- Main findings.

\- Limitations.

\- Relevance to current research.



Acceptance Criteria:



\- Setiap baris matriks terhubung dengan sumber.

\- Informasi yang tidak ditemukan tidak boleh diisi dengan asumsi.

\- Peneliti dapat membedakan informasi eksplisit dari interpretasi.

\- Data matriks dapat diperbarui tanpa mengubah PDF sumber.



\## FR-09 — Evidence-Based Synthesis



Sistem harus membantu melakukan sintesis lintas literatur.



Kemampuan yang dibutuhkan:



\- Membandingkan temuan dari beberapa artikel.

\- Mengidentifikasi persamaan dan perbedaan.

\- Mengelompokkan hasil berdasarkan tema.

\- Menemukan kontradiksi atau perbedaan metodologi.

\- Menyusun research gap berdasarkan evidence yang tersedia.



Acceptance Criteria:



\- Sintesis menyertakan referensi evidence yang digunakan.

\- Perbedaan hasil penelitian tidak disamarkan menjadi konsensus.

\- Sistem dapat menyatakan bahwa bukti tidak cukup.

\- Interpretasi model dapat dibedakan dari hasil penelitian yang dikutip.



\## FR-10 — Thesis Drafting Assistance



Sistem harus mendukung penyusunan naskah secara modular.



Target awal:



\- Bab I: Pendahuluan.

\- Bab II: Tinjauan Pustaka dan Landasan Teori.

\- Bab III: Metodologi Penelitian.



Acceptance Criteria:



\- Naskah dapat disusun per bab dan subbab.

\- Draft dapat menggunakan evidence yang dipilih peneliti.

\- Klaim yang memerlukan sumber dapat diidentifikasi.

\- Sitasi yang digunakan harus merujuk ke sumber yang tersedia.

\- Paragraf hasil sintesis tidak boleh disamarkan sebagai kutipan langsung.

\- Peneliti dapat meninjau dan merevisi hasil sebelum dianggap final.



\## FR-11 — Citation Validation



Sistem harus membantu memeriksa hubungan antara klaim dalam naskah dan sumber bibliografinya.



Acceptance Criteria:



\- Sitasi yang tidak memiliki sumber terdaftar dapat ditandai.

\- Referensi bibliografi yang tidak digunakan dapat diidentifikasi.

\- Informasi bibliografi yang belum diverifikasi dapat ditandai.

\- Setiap klaim yang diperiksa dapat ditelusuri ke evidence terkait apabila tersedia.

\- Sistem tidak boleh mengklaim suatu sitasi valid hanya karena format penulisannya benar.



\## FR-12 — DOCX Production



Sistem harus menyediakan jalur produksi dokumen Word berdasarkan pedoman akademik yang ditentukan.



Acceptance Criteria:



\- Struktur heading dan subheading konsisten.

\- Format sitasi mengikuti gaya yang dipilih.

\- Daftar pustaka dihasilkan dari metadata yang telah diverifikasi.

\- Format dokumen dapat disesuaikan dengan template kampus.

\- Isi dan struktur naskah tidak berubah hanya karena proses formatting.



FR-12 merupakan fitur lanjutan dan tidak menjadi blocker bagi pengembangan literature pipeline.



\## FR-13 — Operational CLI Interface



Sistem harus menyediakan antarmuka CLI yang konsisten agar komponen Python dapat dipanggil oleh manusia maupun AI agent.



Acceptance Criteria:



\- Setiap subcommand memiliki dokumentasi penggunaan.

\- Parameter input dan output terdokumentasi.

\- Output dapat digunakan oleh proses lanjutan.

\- Exit code dan error handling konsisten.

\- Perintah tidak memerlukan pembacaan ulang kode implementasi untuk penggunaan normal.

\- Perubahan CLI harus disertai pembaruan dokumentasi.



Nama command, format argumen, dan struktur output final ditetapkan dalam `CLI\_REFERENCE.md`, bukan dikunci sepihak dalam PRD.



\---



\# 6. System Architecture Requirements



PRD ini menetapkan batas tanggung jawab antarlapisan, bukan implementasi rinci setiap modul.



\## L1 — Source Layer



Menyimpan PDF asli dan sumber penelitian.



\## L2 — Local Processing Layer



Menangani:



\- PDF profiling.

\- Hashing.

\- Metadata extraction.

\- Text extraction.

\- Selective OCR.

\- Data normalization.



\## L3 — Indexing \& Evidence Layer



Menangani:



\- Local full-text search.

\- Source index.

\- Metadata index.

\- Evidence storage.

\- Literature matrix.



\## L4 — Reasoning Layer



Menggunakan AI agent untuk:



\- Analisis literatur.

\- Perbandingan dan sintesis.

\- Pengembangan argumentasi.

\- Penyusunan draft.

\- Review dan validasi berbasis evidence.



\## L5 — Thesis Production Layer



Menangani:



\- Struktur naskah.

\- Citation management.

\- DOCX generation.

\- Formatting.

\- Final document preparation.



\## L6 — Quality Assurance Layer



Menangani:



\- Data validation.

\- Evidence traceability.

\- Citation validation.

\- Regression testing.

\- Output quality review.



Detail arsitektur, aliran data, dan keputusan teknologi dicatat dalam `ARCHITECTURE.md`.



\---



\# 7. Data Contracts \& Interoperability



Data contract merupakan persyaratan wajib sebelum komponen ingestion, indexing, retrieval, dan evidence management dikembangkan secara terpisah.



`DATA\_CONTRACTS.md` menjadi sumber kebenaran untuk skema data.



Kontrak minimum yang harus didefinisikan:



1\. Source Manifest.

2\. Document Metadata.

3\. Extracted Page Record.

4\. Search Index Record.

5\. Evidence Record.

6\. Literature Matrix Record.



Setiap kontrak harus mendefinisikan:



\- Field name.

\- Data type.

\- Required atau optional.

\- Allowed values.

\- Unique identifier.

\- Referential relationship.

\- Validation rules.

\- Versioning policy.

\- Error atau missing-data behavior.



Perubahan kontrak harus terdokumentasi dan tidak boleh merusak kompatibilitas komponen yang sudah bergantung padanya tanpa migrasi yang direncanakan.



Skema final tidak ditentukan dalam PRD ini. Spesifikasinya menjadi tanggung jawab `DATA\_CONTRACTS.md`.



\---



\# 8. Non-Functional Requirements



\## NFR-01 — Hardware Compatibility



Target operasional awal adalah laptop dengan RAM 8 GB.



Sistem harus mengutamakan:



\- Pemrosesan bertahap.

\- Low-memory operation.

\- Pembatasan concurrency.

\- Tidak memuat seluruh corpus ke RAM sekaligus.

\- OCR selektif.

\- Indeks lokal yang ringan.

\- Retrieval berdasarkan kebutuhan.



\## NFR-02 — Platform Compatibility



Lingkungan utama pengembangan dan penggunaan adalah Windows 11.



Komponen harus memiliki prosedur instalasi dan eksekusi yang terdokumentasi.



\## NFR-03 — Local-First Operation



Fungsi inti literature processing dan retrieval harus dapat berjalan tanpa ketergantungan terhadap layanan cloud berbayar.



Koneksi eksternal hanya digunakan apabila diperlukan untuk fungsi tambahan yang telah disetujui.



\## NFR-04 — Reliability



\- Pemrosesan dokumen harus dapat dilanjutkan.

\- Kegagalan satu dokumen tidak boleh merusak seluruh corpus.

\- Hasil pemrosesan yang sudah valid tidak perlu dihitung ulang tanpa alasan.

\- Data sumber dan hasil pemrosesan harus memiliki hubungan yang dapat dipulihkan.



\## NFR-05 — Maintainability



\- Komponen Python memiliki tanggung jawab yang jelas.

\- Skema data terdokumentasi.

\- CLI memiliki antarmuka konsisten.

\- Perubahan implementasi dapat dilacak.

\- Instruksi operasional tidak bergantung pada ingatan satu sesi AI.



\## NFR-06 — Reproducibility



Hasil pemrosesan harus dapat ditelusuri ke:



\- File sumber.

\- Versi atau checksum sumber.

\- Versi pipeline yang digunakan apabila tersedia.

\- Waktu pemrosesan.

\- Status pemrosesan.



\---



\# 9. Success Metrics \& Guardrail Metrics



Target numerik akan ditentukan setelah baseline pipeline tersedia. Sistem tidak boleh menciptakan target performa tanpa pengukuran.



| Success Metric | Pengukuran |

|---|---|

| Ingestion coverage | Proporsi PDF yang berhasil dicatat dan diproses |

| Metadata completeness | Proporsi dokumen dengan metadata yang tersedia |

| Retrieval usefulness | Relevansi hasil terhadap query penelitian |

| Evidence traceability | Proporsi evidence yang memiliki sumber dan lokasi yang dapat ditemukan kembali |

| Citation integrity | Proporsi sitasi yang berhasil ditelusuri ke sumber |

| Processing efficiency | Waktu dan penggunaan sumber daya dalam pemrosesan |

| Token efficiency | Penggunaan token untuk tugas reasoning yang sebanding |

| Draft usefulness | Kualitas draft berdasarkan review peneliti |



\## Guardrail Metrics



| Area | Hal yang Tidak Boleh Dikorbankan |

|---|---|

| Token reduction | Akurasi sintesis |

| Faster retrieval | Kelengkapan konteks sumber |

| Automated citation | Validitas bibliografi |

| Automated drafting | Kualitas argumentasi |

| OCR optimization | Keterbacaan hasil ekstraksi |

| Faster processing | Integritas data dan traceability |



Pengurangan biaya komputasi atau token tidak boleh dianggap sebagai keberhasilan apabila kualitas akademik mengalami penurunan.



\---



\# 10. Acceptance Criteria \& Quality Gates



Sistem tidak dinyatakan selesai hanya karena skrip berhasil dieksekusi.



Setiap fitur harus memenuhi acceptance criteria dan quality gates yang relevan.



Quality gates minimum:



\*\*QG-01 — Source Integrity\*\*



PDF asli tetap tidak berubah dan setiap sumber memiliki identitas yang dapat dilacak.



\*\*QG-02 — Metadata Integrity\*\*



Metadata kandidat dan metadata terverifikasi dibedakan dengan jelas.



\*\*QG-03 — Extraction Reliability\*\*



Status ekstraksi tercatat dan dokumen yang gagal tidak menghilang dari inventaris.



\*\*QG-04 — Search Traceability\*\*



Setiap hasil pencarian memiliki hubungan ke sumber dan lokasi halaman.



\*\*QG-05 — Evidence Integrity\*\*



Evidence dapat ditelusuri ke teks sumber, serta dibedakan dari interpretasi.



\*\*QG-06 — Retrieval Quality\*\*



Hasil retrieval relevan dengan query dan menyediakan konteks yang memadai.



\*\*QG-07 — Citation Integrity\*\*



Sitasi tidak mengarah ke sumber fiktif atau metadata yang belum diverifikasi.



\*\*QG-08 — Operational Reliability\*\*



Pipeline dapat dijalankan dan dilanjutkan tanpa mengulang seluruh proses secara tidak perlu.



\*\*QG-09 — Academic Output Quality\*\*



Draft dapat ditinjau, ditelusuri, dan diperiksa oleh peneliti sebelum digunakan.



Definisi pengujian, metode verifikasi, serta status kelulusan setiap gate dicatat dalam `QUALITY\_GATES.md`.



\---



\# 11. Assumptions \& Dependencies



\## 11.1 Current Assumptions



| ID | Assumption | Status |

|---|---|---|

| AS-01 | Corpus awal berupa PDF jurnal ilmiah | Working assumption |

| AS-02 | Pemrosesan utama dilakukan secara lokal | Confirmed design direction |

| AS-03 | Python menjadi processing layer | Confirmed design direction |

| AS-04 | PyMuPDF digunakan untuk ekstraksi PDF awal | Existing implementation direction |

| AS-05 | SQLite FTS5 cocok untuk kebutuhan pencarian lokal | Candidate, requires environment verification |

| AS-06 | Tidak seluruh dokumen memerlukan OCR | To be validated |

| AS-07 | AI reasoning dilakukan secara selektif | Confirmed design direction |

| AS-08 | Human verification tetap diperlukan | Core product principle |



\## 11.2 External Dependencies



\- Pedoman skripsi resmi dari fakultas atau departemen.

\- Citation style yang diwajibkan.

\- Template DOCX resmi.

\- Keputusan mengenai Zotero atau BibTeX.

\- Ketersediaan metadata bibliografi eksternal apabila integrasi diperlukan.



\## 11.3 Implementation Dependencies



\- Python environment.

\- `uv` sebagai dependency dan environment manager.

\- PyMuPDF.

\- SQLite dengan dukungan pencarian yang diperlukan.

\- Codex CLI sebagai reasoning dan development agent.

\- Dokumentasi operasional bagi AI agent.



Serena, Caveman, RTK, serta perangkat pengelolaan token merupakan bagian dari development workflow. Keberadaan alat tersebut bukan syarat agar produk inti dapat menjalankan literature processing.



\---



\# 12. Risks \& Mitigation



| Risk | Impact | Mitigation |

|---|---|---|

| Metadata extraction keliru | Bibliografi salah | Candidate/verified separation |

| PDF scan tidak terbaca | Evidence hilang | Selective OCR |

| Skema data tidak konsisten | Integrasi gagal | Centralized data contracts |

| Evidence terlepas dari sumber | Klaim tidak dapat diverifikasi | Source and page references |

| LLM membuat klaim berlebihan | Integritas akademik menurun | Evidence-grounded generation |

| Context terlalu besar | Token boros dan fokus menurun | Selective retrieval |

| RAM tidak mencukupi | Pipeline lambat atau gagal | Batch processing dan concurrency limits |

| Perubahan skema merusak data | Data tidak kompatibel | Versioning dan migration policy |

| Formatting tidak sesuai pedoman | Naskah harus diperbaiki manual | DOCX automation setelah pedoman final |



\---



\# 13. Development Phases



\## Phase 0 — Environment \& Existing Pipeline Consolidation



Tujuan:

Merapikan lingkungan pengembangan dan memetakan implementasi yang sudah tersedia.



Deliverables:



\- Python project environment.

\- PDF profiling.

\- Metadata extraction.

\- Text extraction.

\- Folder dan output structure yang konsisten.

\- Implementation status yang dapat diaudit.



Exit Criteria:



\- Struktur proyek terdokumentasi.

\- Implementasi aktual dibedakan dari rencana.

\- Tidak ada asumsi bahwa fitur sudah selesai tanpa bukti.



\## Phase 1 — Data \& Retrieval Foundation



Tujuan:

Membangun fondasi data agar dokumen dapat dicari dan ditelusuri.



Deliverables:



\- Data Contracts.

\- Source manifest.

\- Metadata records.

\- Page-level text records.

\- Local search index.

\- Retrieval CLI.



Exit Criteria:



\- Sumber dapat ditemukan berdasarkan query.

\- Hasil pencarian memiliki lokasi halaman.

\- Data dapat dipanggil kembali secara konsisten.



\## Phase 2 — Evidence Management



Tujuan:

Mengubah hasil retrieval menjadi evidence terstruktur.



Deliverables:



\- Evidence store.

\- Evidence classification.

\- Verification status.

\- Research notes.

\- Literature matrix.



Exit Criteria:



\- Evidence terhubung ke sumber.

\- Temuan dan interpretasi dapat dibedakan.

\- Evidence dapat ditelusuri kembali.



\## Phase 3 — Research Synthesis



Tujuan:

Mendukung analisis lintas literatur.



Deliverables:



\- Cross-paper comparison.

\- Thematic grouping.

\- Methodology comparison.

\- Research gap analysis.

\- Evidence-based synthesis.



Exit Criteria:



\- Sintesis memiliki referensi evidence.

\- Ketidakpastian dan kontradiksi dapat ditampilkan.

\- Klaim tanpa dukungan memadai dapat ditandai.



\## Phase 4 — Thesis Drafting



Tujuan:

Membantu mengembangkan naskah akademik.



Deliverables:



\- Thesis outline.

\- Bab I drafting support.

\- Bab II drafting support.

\- Bab III drafting support.

\- Draft review.

\- Claim-to-evidence checking.



Exit Criteria:



\- Draft dapat ditelusuri ke evidence.

\- Peneliti dapat mengoreksi dan menyetujui isi.

\- Sitasi yang digunakan berasal dari sumber terdaftar.



\## Phase 5 — Citation \& Document Production



Tujuan:

Menghasilkan naskah yang sesuai standar akademik.



Deliverables:



\- Citation integration.

\- Bibliography generation.

\- DOCX output.

\- Template-based formatting.

\- Final citation validation.



Exit Criteria:



\- Gaya sitasi telah ditetapkan.

\- Template dan pedoman kampus tersedia.

\- Dokumen final lolos pemeriksaan struktur, sitasi, dan format.



\---



\# 14. Documentation Architecture



Dokumentasi proyek harus dibagi berdasarkan tanggung jawab.



| Document | Responsibility |

|---|---|

| `PRD.md` | Product vision, scope, requirements, priorities, acceptance criteria |

| `ARCHITECTURE.md` | Components, data flow, technical decisions |

| `DATA\_CONTRACTS.md` | Canonical data schemas and validation rules |

| `CLI\_REFERENCE.md` | Commands, arguments, output, error handling |

| `IMPLEMENTATION\_STATUS.md` | Implemented, partial, pending, blocked |

| `LITERATURE\_PIPELINE.md` | Processing workflow and operational procedure |

| `TOKEN\_EFFICIENCY\_POLICY.md` | Context management and token usage policy |

| `QUALITY\_GATES.md` | Testing and verification requirements |

| `ASSUMPTIONS.md` | Unverified assumptions and validation status |

| `AGENTS.md` | Repository instructions and AI agent operating rules |



Setiap dokumen harus memiliki tanggung jawab yang berbeda dan merujuk ke dokumen otoritatif ketika informasi yang sama diperlukan.



\---



\# 15. Open Decisions



Keputusan berikut belum dikunci dan tidak semuanya menjadi blocker untuk pengembangan core pipeline.



| ID | Decision | Blocks |

|---|---|---|

| OD-01 | Pedoman penulisan kampus | Final document formatting |

| OD-02 | Citation style | Citation formatter |

| OD-03 | Zotero atau BibTeX | Reference integration |

| OD-04 | Template DOCX resmi | DOCX production |

| OD-05 | Metadata API yang akan digunakan | Automated metadata enrichment |

| OD-06 | Cakupan OCR | Advanced PDF processing |

| OD-07 | Pemrosesan gambar dan tabel | Figure/table extraction |

| OD-08 | Bentuk UI final | Dashboard development |



OD-01 sampai OD-04 tidak memblokir literature ingestion, extraction, indexing, retrieval, dan evidence management.



\---



\# 16. Scope Change Policy



Fitur baru tidak otomatis dimasukkan hanya karena memungkinkan untuk dibuat.



Setiap usulan perubahan harus dievaluasi berdasarkan:



1\. Kesesuaian terhadap tujuan utama Thesis Copilot.

2\. Dampak terhadap integritas evidence.

3\. Kompleksitas implementasi.

4\. Kebutuhan komputasi dan memori.

5\. Dampak terhadap penggunaan token.

6\. Ketergantungan terhadap komponen lain.

7\. Risiko menambah pekerjaan pemeliharaan.



Prioritas diberikan kepada fitur yang memperkuat reliability, traceability, dan kualitas evidence.



Fitur kosmetik atau otomatisasi tambahan tidak boleh menghambat penyelesaian fondasi sistem.



\---



\# 17. Current Document Status



\*\*Draft for Architecture \& Requirements Review\*\*



PRD ini merupakan rancangan kebutuhan produk, bukan pernyataan bahwa semua fitur telah diimplementasikan.



Sebelum status `Frozen v1.0`, dokumen harus direkonsiliasi dengan:



\- `ARCHITECTURE.md`

\- `IMPLEMENTATION\_STATUS.md`

\- `LITERATURE\_PIPELINE.md`

\- Struktur proyek dan implementasi aktual

\- `DATA\_CONTRACTS.md`

\- `CLI\_REFERENCE.md`



PRD baru dapat dianggap siap menjadi baseline implementasi setelah konflik kebutuhan, keputusan teknis, dan acceptance criteria diselesaikan.



\*\*Definition of Frozen:\*\*



\- Scope MVP disetujui.

\- Functional requirements memiliki acceptance criteria.

\- Data contracts telah ditetapkan.

\- Batas arsitektur telah jelas.

\- Dependencies dan assumptions tercatat.

\- Quality gates memiliki metode verifikasi.

\- Open decisions telah dipisahkan berdasarkan fase yang diblokir.



\---



\*\*End of Document — Thesis Copilot PRD v1.1 Draft\*\*

