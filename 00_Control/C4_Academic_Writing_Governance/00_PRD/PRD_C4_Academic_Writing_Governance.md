# PRD — C4 Academic Writing Governance System

**Nama sistem:** C4 Academic Writing Governance (C4-AWG)  
**Versi:** 1.0.0  
**Status:** Draft spesifikasi siap diuji  
**Bahasa utama:** Bahasa Indonesia; istilah kognitif dan akademik dapat memakai padanan Inggris  
**Cakupan:** Artikel ilmiah, proposal penelitian, skripsi, tesis, disertasi, laporan penelitian  
**Pengguna utama:** Peneliti/mahasiswa dan AI assistant yang membantu penulisan atau penelaahan akademik

---

## 1. Ringkasan eksekutif

C4-AWG adalah seperangkat aturan penulisan dan penelaahan akademik yang menggunakan **Revised Bloom's Taxonomy** sebagai alat untuk memeriksa ketepatan operasi kognitif dalam kalimat, rumusan masalah, tujuan penelitian, metode, analisis, dan pembahasan.

Sistem ini berfokus pada C4 (*Analyze*), tetapi **tidak memaksa seluruh naskah atau seluruh tujuan penelitian berada pada C4**. Sistem menentukan level berdasarkan tindakan lengkap—verba, objek, operasi, bukti, dan keluaran—bukan berdasarkan satu kata kerja secara mekanis.

C4 dioperasionalkan melalui tiga subproses revisi:
1. **Differentiating:** membedakan komponen/kondisi yang relevan dan tidak relevan atau memiliki karakteristik berbeda.
2. **Organizing:** mengorganisasikan unsur menjadi struktur atau hubungan yang koheren.
3. **Attributing:** menelusuri asumsi, perspektif, tujuan, atau kemungkinan sumber/mekanisme pola berdasarkan bukti.

Sistem menghubungkan setiap tindakan analitis dengan metode, bukti, dan keluaran yang dapat diperiksa. Aturan ini juga menjaga batas C1–C6, membedakan analisis dari penerapan, evaluasi, dan penciptaan, serta mencegah *academic slop* berupa verba bombastis yang tidak dijalankan oleh metode.

## 2. Latar belakang dan masalah

### 2.1 Masalah utama

Dalam penulisan akademik berbantuan AI, kata kerja seperti *menganalisis*, *mengidentifikasi*, *membandingkan*, *mengembangkan*, *memvalidasi*, dan *mengoptimalkan* sering dipilih karena terdengar akademik, bukan karena mencerminkan operasi penelitian yang benar-benar dilakukan.

Akibatnya:
- rumusan masalah dan tujuan penelitian dapat mengklaim operasi C4 padahal kegiatan sebenarnya hanya mengingat, menjelaskan, atau menerapkan prosedur;
- evaluasi C5 disamarkan sebagai analisis C4;
- penerapan metode yang sudah ada diklaim sebagai pengembangan C6;
- tujuan tidak terhubung dengan metode, data, bukti, dan keluaran;
- hubungan korelasional dapat ditulis seolah-olah kausal;
- AI menghasilkan paragraf penuh istilah akademik tetapi miskin tindakan analitis yang bisa diperiksa.

### 2.2 Prinsip dasar dari referensi C4

Dokumen referensi C4 yang disediakan pengguna menegaskan:
- klasifikasi verba tidak universal dan tidak dapat ditetapkan hanya dari kata tunggal;
- C4 Analyze berarti memecah materi menjadi bagian dan memeriksa hubungan antarbagian serta hubungan bagian terhadap keseluruhan;
- tiga subproses Revised Bloom untuk C4 ialah differentiating, organizing, dan attributing;
- Bloom adalah taksonomi tujuan/proses kognitif, bukan standar tunggal tata bahasa proposal atau mutu penelitian;
- jenis pengetahuan (factual, conceptual, procedural, metacognitive) perlu dibaca bersama proses kognitif;
- tujuan C4 harus memiliki objek, operasi, relasi/struktur, evidence, dan keluaran analitis yang dapat diperiksa.

### 2.3 Problem statement

> Peneliti dan AI assistant membutuhkan kaidah penulisan yang dapat membedakan tindakan analitis C4 dari tindakan pada level kognitif lain, serta memastikan bahwa setiap klaim analisis memiliki objek, operasi, hubungan, evidence, metode, dan keluaran yang dapat ditelusuri.

## 3. Tujuan dan hasil yang diharapkan

### 3.1 Goals

1. Mengklasifikasikan fungsi kognitif kalimat akademik secara kontekstual, bukan mekanis.
2. Memeriksa apakah kalimat yang diklaim sebagai C4 benar-benar menjalankan differentiating, organizing, atau attributing.
3. Menyelaraskan rumusan masalah, tujuan, metode, evidence, dan keluaran penelitian.
4. Menjaga batas antara C4, C5, dan C6.
5. Mengurangi *academic slop*: klaim berlebihan, kata kerja hiasan, repetisi, dan paragraf tanpa fungsi argumentatif.
6. Menyediakan aturan yang dapat digunakan ulang dalam artikel ilmiah, proposal, skripsi, tesis, dan disertasi lintas disiplin.
7. Menyediakan format audit yang dapat dibaca manusia maupun AI.

### 3.2 Non-goals

C4-AWG **tidak**:
- menjadikan C4 sebagai level wajib bagi semua tujuan penelitian;
- menganggap kata kerja tertentu otomatis berada pada C4;
- menggantikan pedoman penulisan universitas, gaya sitasi, etika penelitian, atau standar pelaporan disiplin;
- menilai validitas ilmiah suatu teori hanya dari level Bloom;
- menggantikan peer review, pembimbing, atau penilaian ahli bidang;
- menghasilkan data, hasil eksperimen, hubungan kausal, referensi, atau novelty;
- mengubah operasi C3/C5/C6 menjadi C4 hanya agar terdengar lebih tinggi;
- menjamin bahwa tulisan bebas plagiarisme hanya melalui perubahan gaya bahasa.

## 4. Pengguna dan konteks penggunaan

| Pengguna | Kebutuhan | Hasil yang dibutuhkan |
|---|---|---|
| Mahasiswa/peneliti | Menulis tujuan, pertanyaan, metode, analisis, dan pembahasan yang presisi | Kalimat yang selaras dengan operasi dan metode penelitian |
| Penulis artikel ilmiah | Menyampaikan analisis hasil tanpa klaim berlebihan | Argumen yang dapat ditelusuri ke data dan literatur |
| Pembimbing/reviewer | Memeriksa apakah tujuan dijawab oleh metode dan hasil | Audit alignment dan catatan ketidakselarasan |
| AI writing assistant | Membantu tanpa memilih verba secara kosmetik | Klasifikasi, alasan, revisi, dan daftar kekurangan evidence |

### 4.1 Mode penggunaan

- **Drafting mode:** membantu menyusun kalimat/struktur, sambil menandai asumsi dan informasi yang belum tersedia.
- **Review mode:** menilai kalimat atau bagian naskah yang sudah ada.
- **Alignment mode:** memeriksa konsistensi pertanyaan–tujuan–metode–evidence–output.
- **C4 mode:** audit khusus untuk kalimat atau tujuan yang dimaksudkan sebagai tindakan C4.
- **Whole-document mode:** audit naskah secara bertahap; tidak perlu mengklasifikasikan setiap kalimat jika tidak relevan.

## 4.1 Penyesuaian berdasarkan jenis dokumen

| Konteks | Penekanan C4 | Guardrail |
|---|---|---|
| Proposal penelitian | Rumusan masalah, tujuan analitis, kerangka konseptual, rencana analisis | Bahasa prospektif; tujuan harus dapat dijawab oleh metode yang direncanakan |
| Artikel hasil penelitian | Analisis data, pola, hubungan, perbandingan, dan interpretasi hasil | Hanya klaim yang benar-benar didukung analisis yang dilakukan |
| Tinjauan pustaka | Diferensiasi pendekatan, pengorganisasian tema, atribusi asumsi/penjelasan | Jangan membuat research gap dari ketiadaan paper di satu database saja |
| Metodologi | Struktur variabel, alur prosedur, hubungan antar-komponen | Menerapkan prosedur mapan umumnya C3; merancang metode baru dapat C6 |
| Pembahasan | Menghubungkan hasil dengan teori/literatur dan menelusuri pola | Korelasi tidak otomatis membuktikan sebab; evaluasi terhadap kriteria dapat C5 |

## 5. Model konseptual dan aturan klasifikasi

### 5.1 Revised Bloom's Taxonomy

| Level | Proses | Fungsi ringkas |
|---|---|---|
| C1 | Remember | Mengingat, menyebut, mengidentifikasi fakta |
| C2 | Understand | Menjelaskan atau menafsirkan makna |
| C3 | Apply | Menerapkan prosedur, algoritma, atau metode |
| **C4** | **Analyze** | Mengurai, membedakan, mengorganisasikan, dan menelusuri dasar pola/relasi |
| C5 | Evaluate | Menilai atau memvalidasi berdasarkan kriteria |
| C6 | Create | Merancang, memformulasikan, atau menghasilkan struktur/metode baru |

### 5.2 Proses C4

| Subproses | Pertanyaan pemeriksaan | Contoh keluaran |
|---|---|---|
| C4.1 Differentiating | Komponen/kondisi relevan apa yang dipisahkan atau dibedakan? | Kriteria pembeda, segmentasi, kelompok kondisi |
| C4.2 Organizing | Bagaimana unsur-unsur saling berhubungan dan membentuk struktur? | Peta relasi, matriks, diagram, struktur konseptual |
| C4.3 Attributing | Asumsi, dasar, atau mekanisme apa yang mungkin menjelaskan pola? | Penjelasan berbasis evidence dan batas inferensi |

### 5.3 Empat elemen wajib dalam penilaian C4

1. **Objek:** apa yang dianalisis?
2. **Operasi:** apa yang dilakukan terhadap objek?
3. **Relasi/struktur/pola:** hubungan atau konfigurasi apa yang diperiksa?
4. **Evidence/output:** data, teori, prosedur, artefak, atau hasil apa yang memungkinkan analisis diperiksa?

Untuk penerapan akademik, sistem juga harus memeriksa:
5. **Metode:** prosedur apa yang menghasilkan evidence?
6. **Alignment:** apakah metode dan data benar-benar dapat menjawab tujuan?

## 6. Prinsip dan kebijakan penulisan

### 6.1 Prinsip utama

- Mulai dari pekerjaan penelitian yang benar-benar dilakukan, baru pilih verba.
- Klasifikasikan kalimat lengkap, bukan kata kerja tunggal.
- Gunakan C4 hanya jika operasi analitis nyata.
- Satu kalimat boleh memiliki lebih dari satu level; pecah bila aksi berbeda perlu dinilai terpisah.
- Gunakan verba paling sederhana yang akurat.
- Jangan menumpuk verba jika tidak ada keluaran/metode terpisah untuk setiap tindakan.
- Bedakan fakta sumber, interpretasi penulis, hipotesis, dan hal yang belum diketahui.
- Jangan menyatakan kausalitas dari korelasi atau asosiasi saja.
- Proposal menggunakan bahasa rencana/ekspektasi; artikel hasil menggunakan bahasa hasil yang benar-benar diperoleh.
- Jangan mengarang hasil atau menulis seolah-olah eksperimen telah selesai pada proposal.

### 6.2 Batas antarlevel

| Level | Contoh tindakan | Jika terjadi dalam penelitian |
|---|---|---|
| C1 | Menyebutkan jenis sensor | Menyajikan daftar spesifikasi |
| C2 | Menjelaskan prinsip kerja sensor | Memaparkan konsep dan makna |
| C3 | Mengimplementasikan algoritma | Menjalankan prosedur yang telah ditetapkan |
| C4 | Membedakan pola residual atau memetakan relasi variabel | Menghasilkan struktur/pola analitis |
| C5 | Mengevaluasi model terhadap ground truth atau kriteria | Memberi penilaian berbasis standar |
| C6 | Merancang metode/model baru | Menghasilkan rancangan yang koheren dan berbeda |

### 6.3 Verba ambigu

Verba seperti *mengidentifikasi, membandingkan, mengklasifikasikan, menjelaskan, menginterpretasikan, menghitung, memilih, menentukan,* dan *menguji* tidak boleh diberi label C4 otomatis. Sistem wajib menjelaskan operasi dan konteks yang membuatnya C4 atau bukan C4.

### 6.4 Atribusi dan kausalitas

Untuk C4.3, gunakan ungkapan yang sesuai kekuatan evidence:
- *mengindikasikan*;
- *konsisten dengan*;
- *diduga berkaitan dengan*;
- *menelusuri kemungkinan kontribusi*.

Hindari *menyebabkan, membuktikan penyebab,* atau *menentukan mekanisme* jika desain dan evidence tidak mendukung inferensi kausal.

## 7. Kebutuhan fungsional

| ID | Kebutuhan | Prioritas | Kriteria penerimaan |
|---|---|---|---|
| FR-01 | Mengklasifikasikan fungsi kalimat | Must | Output menyebut level dan alasan berdasarkan operasi lengkap |
| FR-02 | Menguji klaim C4 | Must | Output memeriksa objek, operasi, relasi, evidence, output |
| FR-03 | Mengidentifikasi subproses C4 | Must | Memilih differentiating, organizing, attributing, atau kombinasi yang beralasan |
| FR-04 | Membandingkan C4 dengan C1–C6 | Must | Tidak memaksa semua kalimat menjadi C4 |
| FR-05 | Memeriksa alignment tujuan–metode | Must | Setiap tujuan dipetakan ke data, metode, evidence, dan output |
| FR-06 | Menghasilkan revisi kalimat | Must | Revisi mempertahankan maksud penulis dan tidak menambah klaim |
| FR-07 | Menyatakan confidence | Must | Confidence high/medium/low disertai alasan |
| FR-08 | Mendeteksi klaim kausal berlebihan | Must | Menandai korelasi/inferensi yang ditulis sebagai sebab |
| FR-09 | Memisahkan fakta, interpretasi, hipotesis, unknown | Must | Label dicantumkan bila relevan |
| FR-10 | Menggunakan bank verba sebagai referensi | Should | Verba disajikan sebagai kandidat, bukan aturan mutlak |
| FR-11 | Mendukung mode artikel dan proposal | Must | Perbedaan status hasil aktual vs rencana dijaga |
| FR-12 | Audit bagian/naskah secara batch | Should | Ringkasan temuan dan tabel per kalimat dapat dihasilkan |
| FR-13 | Memakai konteks disiplin | Should | Contoh, istilah, dan standar diambil dari profil disiplin yang tersedia |
| FR-14 | Menghasilkan matriks alignment | Must | Tabel pertanyaan–tujuan–metode–evidence–output tersedia |
| FR-15 | Menjaga jejak perubahan | Should | Kalimat asli, revisi, alasan, dan keputusan penulis tetap tercatat |

## 8. Alur kerja pengguna

### Workflow A — Review satu kalimat

1. Pengguna memberikan kalimat dan konteks section.
2. AI menentukan fungsi kalimat.
3. AI mengidentifikasi verba utama, objek, knowledge dimension, dan operasi.
4. AI menilai level Bloom paling mungkin.
5. Jika calon C4, AI memeriksa subproses dan unsur wajib C4.
6. AI menyatakan evidence/metode/output yang dibutuhkan.
7. AI memberi revisi jika perlu.
8. Pengguna menerima, menolak, atau mengedit revisi.

### Workflow B — Merumuskan tujuan penelitian

1. Ekstrak masalah dan pertanyaan penelitian.
2. Identifikasi kegiatan nyata yang akan dilakukan.
3. Pecah tujuan yang berisi beberapa aksi berbeda.
4. Klasifikasikan tiap aksi (C1–C6).
5. Petakan ke metode, data, evidence, dan keluaran.
6. Tandai keputusan yang belum tersedia.
7. Susun tujuan final dengan verba yang sesuai.

### Workflow C — Audit proposal/artikel

1. Tentukan jenis dokumen dan disiplin.
2. Baca struktur dan tujuan tiap bagian.
3. Audit kalimat yang membuat klaim analitis atau metodologis.
4. Bangun matriks tujuan–metode–evidence–output.
5. Periksa istilah, klaim, kausalitas, citation traceability, dan status hasil.
6. Berikan daftar temuan berdasarkan prioritas.
7. Jangan menulis ulang seluruh dokumen jika perbaikan lokal cukup.

## 9. Format keluaran standar

Untuk review kalimat:

- **Kalimat asli**
- **Fungsi kalimat**
- **Verba utama dan objek**
- **Level Bloom:** C1–C6 / campuran / belum dapat ditentukan
- **Subproses C4:** differentiating / organizing / attributing / tidak berlaku
- **Confidence:** high / medium / low
- **Alasan klasifikasi**
- **Relasi/struktur yang diperiksa**
- **Evidence dan metode yang dibutuhkan**
- **Keluaran analitis yang dapat diperiksa**
- **Risiko klaim/asumsi**
- **Revisi yang disarankan**
- **Informasi yang masih belum diketahui**

Untuk audit batch, hasil dikelompokkan:
1. valid/tepat;
2. perlu diperjelas;
3. salah level;
4. tidak didukung metode/evidence;
5. klaim berlebihan atau berisiko.

## 10. Rubrik editorial C4

Gunakan skor 0–2 untuk setiap dimensi:

| Dimensi | 0 | 1 | 2 |
|---|---|---|---|
| Objek analisis | Tidak jelas | Umum | Spesifik/terukur |
| Operasi analitis | Verba hiasan | Ada tetapi kabur | Mengurai/membedakan/mengorganisasikan/mengatribusikan jelas |
| Relasi/struktur | Tidak ada | Ada tetapi tidak spesifik | Jelas dan dapat diperiksa |
| Evidence | Tidak ada | Disebut umum | Data/teori/metode jelas |
| Output | Tidak jelas | Keluaran umum | Hasil analisis dapat diperiksa |

Interpretasi:
- 0–3: belum menunjukkan C4 secara jelas;
- 4–6: indikasi C4, perlu konkretisasi;
- 7–8: cukup kuat;
- 9–10: sangat jelas dan dapat ditelusuri.

**Status rubrik:** alat editorial internal. Bukan instrumen psikometrik tervalidasi, bukan rubrik resmi Bloom, dan bukan ukuran tunggal mutu akademik.

## 11. Kebutuhan nonfungsional dan guardrails

- **Akurasi konseptual:** tidak mengklasifikasikan berdasarkan verb tunggal.
- **Traceability:** alasan klasifikasi dapat ditelusuri ke kalimat, metode, dan evidence.
- **Disiplin sumber:** jangan mengarang kutipan, data, referensi, atau fakta.
- **Konsistensi:** gunakan Revised Bloom, kecuali institusi meminta model lain.
- **Ekonomis token:** baca referensi dan bagian dokumen yang relevan saja; jangan mengulang seluruh bank verba pada setiap jawaban.
- **Preservasi suara penulis:** revisi tidak boleh mengganti argumen atau menambah klaim tanpa persetujuan.
- **Portabilitas:** dapat digunakan di ChatGPT, Codex, dan AI assistant lain melalui file Markdown/YAML.
- **Auditability:** simpan alasan, confidence, dan perubahan yang diusulkan.
- **Domain neutrality:** contoh fisika/instrumentasi merupakan modul, bukan standar universal.

## 12. Kriteria penerimaan keseluruhan

Sistem dinyatakan siap dipakai untuk uji pilot jika:

1. Dapat membedakan kalimat C4 yang valid dari kalimat yang hanya menggunakan verba C4.
2. Dapat mengklasifikasikan setidaknya satu contoh berbeda untuk setiap level C1–C6.
3. Dapat mengidentifikasi tiga subproses C4 secara tepat dan memberi alasan.
4. Dapat menolak klasifikasi C4 ketika objek, operasi, relasi, atau evidence tidak jelas.
5. Dapat mengembalikan verba C5/C6 bila lebih tepat, tanpa memaksakan C4.
6. Dapat memeriksa alignment satu tujuan penelitian dengan metode dan output.
7. Dapat menandai klaim kausal yang tidak didukung.
8. Tidak mengarang data, referensi, hasil, atau keputusan metodologis.
9. Menghasilkan revisi yang lebih spesifik tanpa menambah isi ilmiah yang tidak ada.
10. Dapat digunakan tanpa instalasi paket Python atau layanan eksternal.

## 13. Metrik keberhasilan pilot

Metrik berikut digunakan untuk mengevaluasi sistem, bukan diklaim sebagai hasil yang sudah tercapai:

- Persentase kalimat berlabel C4 yang lolos audit objek–operasi–relasi–evidence–output.
- Persentase tujuan penelitian yang terhubung dengan metode dan keluaran.
- Jumlah salah klasifikasi C4 vs C5/C6 yang ditemukan reviewer manusia.
- Jumlah klaim kausal atau novelty berlebihan yang berhasil ditandai.
- Proporsi revisi AI yang diterima tanpa mengubah maksud penulis.
- Waktu/token untuk mengaudit satu bagian dibandingkan review tanpa skill.

Target numerik ditetapkan setelah pilot dan tidak boleh dibuat seolah-olah hasil benchmark.

## 14. Dependencies dan artefak

Wajib:
- `SKILL.md` — instruksi operasional AI.
- `C4_Academic_Analysis_Vocabulary.md` — bank verba, definisi, contoh, dan prompt rujukan.
- `c4_academic_writing_policy.yaml` — kebijakan terstruktur.
- `C4_SENTENCE_REVIEW_TEMPLATE.md` — format audit.
- `C4_ALIGNMENT_MATRIX.csv` — pemetaan tujuan/metode/evidence/output.

Opsional:
- pedoman penulisan universitas atau jurnal target;
- profil disiplin;
- research context handoff;
- pedoman sitasi (APA/IEEE/Vancouver/Chicago, sesuai target);
- template proposal/artikel yang diwajibkan institusi.

Tidak ada runtime dependency wajib (Python package, API, database, atau MCP server) untuk menjalankan skill dasar. Connector bibliografi atau reference manager dapat dipakai bila tersedia, tetapi bukan prasyarat klasifikasi Bloom.

## 15. Risiko dan mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Verba diklasifikasikan secara mekanis | Salah level | Wajib menilai seluruh tindakan dan konteks |
| C4 dianggap level terbaik | Tujuan dipaksakan | Gunakan level yang jujur terhadap pekerjaan |
| Attributing menjadi klaim kausal | Overclaim ilmiah | Batasi bahasa sesuai kekuatan evidence |
| Rubrik dianggap instrumen resmi | Salah klaim metodologis | Beri label rubrik editorial internal |
| Contoh satu disiplin dianggap universal | Transfer tidak tepat | Gunakan profil disiplin opsional |
| Revisi AI mengubah maksud | Distorsi argumen | Tampilkan kalimat asli dan alasan perubahan |
| Terlalu banyak keluaran audit | Boros token | Mode ringkas/batch dan pemanggilan referensi selektif |

## 16. Rencana adopsi

1. **Pilot manual:** uji pada 10–20 kalimat tujuan, rumusan masalah, metode, dan pembahasan.
2. **Calibration:** minta peneliti/reviewer menilai klasifikasi AI; catat perbedaan.
3. **Refinement:** perbaiki contoh, aturan ambigu, dan rubrik.
4. **Integration:** pasang skill di Codex dan masukkan instruksi ringkas ke ChatGPT Project/Custom Instructions.
5. **Governance:** versi kebijakan dan taxonomy reference; jangan ubah klasifikasi verba tanpa mencatat sumber dan alasan.

## 17. Sumber konseptual yang digunakan

Sumber utama diambil dari dokumen referensi yang disediakan pengguna:
- Anderson & Krathwohl (2001), *A Taxonomy for Learning, Teaching, and Assessing*.
- Krathwohl (2002), “A Revision of Bloom's Taxonomy: An Overview.”
- Newton, Da Silva, & Peters (2020), “A Pragmatic Master List of Action Verbs for Bloom's Taxonomy.”
- Stanny (2016), “Re-evaluating Bloom's Taxonomy: What Measurable Verbs Can and Cannot Say about Student Learning.”
- Biggs & Collis (1982), *Evaluating the Quality of Learning: The SOLO Taxonomy*.

**Catatan:** PRD ini mengoperasionalkan isi referensi C4 yang diberikan. Ia tidak mengklaim telah melakukan verifikasi bibliografi eksternal baru atau menetapkan daftar verba universal.
