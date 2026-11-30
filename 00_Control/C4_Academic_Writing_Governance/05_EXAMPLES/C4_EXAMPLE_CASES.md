# Contoh Kasus — C4 Academic Writing Governance

Contoh ini bersifat ilustratif. Contoh tidak mengunci metodologi atau menyatakan bahwa data tertentu tersedia.

## Kasus 1 — Verba "mengidentifikasi"

**Kalimat:** "Mengidentifikasi jenis sensor yang digunakan pada stasiun meteorologi."

- Fungsi: mencatat/mengenali fakta.
- Level paling mungkin: C1/C2.
- Mengapa bukan otomatis C4: tidak ada komponen yang dipisahkan melalui analisis pola atau relasi.
- Revisi jika maksudnya C4: "Membedakan kelompok sensor berdasarkan besaran terukur, prinsip transduksi, dan peran pengukurannya dalam sistem."

## Kasus 2 — Differentiating

**Kalimat:** "Membedakan deviasi pengukuran yang konsisten dengan variasi lingkungan dari deviasi yang mengindikasikan gangguan instrumen berdasarkan karakteristik residual dan pengukuran pendukung."

- Level: C4.1, bila fitur dan pembeda benar-benar dianalisis.
- Evidence: residual, kanal pendukung, kondisi lingkungan, dan label/rujukan independen bila ada.
- Risiko: tanpa ground truth, hasilnya tidak membuktikan penyebab fault.

## Kasus 3 — Organizing

**Kalimat:** "Memetakan hubungan antarvariabel berdasarkan persamaan dan asumsi fisis yang digunakan dalam model."

- Level: C4.2 bila hubungan dan struktur dipetakan.
- Output: diagram/matriks relasi, definisi variabel, satuan, dan domain validitas.
- Risiko: jangan memasukkan variabel turunan yang membocorkan informasi target tanpa mengungkapkannya.

## Kasus 4 — Attributing

**Kalimat:** "Menelusuri kemungkinan kontribusi kondisi atmosfer dan respons instrumen terhadap pola residual."

- Level: C4.3 jika atribusi ditopang analisis dan bukti.
- Wording hati-hati: "kemungkinan kontribusi", bukan "penyebab".
- Output: pola residual lintas kondisi, analisis sensitivitas, atau bukti pendukung lain.

## Kasus 5 — C3, bukan C4

**Kalimat:** "Mengimplementasikan algoritma regresi yang telah dipilih."

- Level: C3.
- Alasan: menjalankan prosedur/metode mapan.
- Jangan menggantinya dengan "mengembangkan" kecuali ada rancangan baru.

## Kasus 6 — C5, bukan C4

**Kalimat:** "Mengevaluasi model berdasarkan MAE, RMSE, dan kesesuaian terhadap standar pengukuran."

- Level: C5.
- Alasan: menilai performa terhadap metrik/kriteria.
- Analisis distribusi atau struktur error yang mendasari penilaian dapat menjadi tindakan C4 terpisah.

## Kasus 7 — C6, bukan C4

**Kalimat:** "Merancang kerangka model baru yang menggabungkan dua mekanisme estimasi."

- Level: C6 bila menghasilkan rancangan baru yang koheren.
- C4 dapat hadir sebagai kegiatan pendahuluan untuk menganalisis interaksi mekanisme, tetapi bukan label utama aksi desain.

## Kasus 8 — Kalimat C4 terlalu umum

**Asli:** "Menganalisis performa model."

Masalah: objek dan dimensi terlalu umum; bisa hanya menghitung metrik.

**Lebih spesifik bila memang dilakukan:** "Menganalisis distribusi residual model pada kelompok kondisi pengamatan yang berbeda untuk mengidentifikasi pola deviasi yang konsisten."

Klaim tersebut hanya layak jika pengelompokan kondisi dan analisis residual memang direncanakan atau telah dilakukan.
