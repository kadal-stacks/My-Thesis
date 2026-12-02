# Dependencies & Integration — C4 Academic Writing Governance

**Version:** 1.0.0  
**Purpose:** Menjelaskan file yang wajib dibawa agar aturan C4 dapat digunakan secara konsisten di Codex dan ChatGPT.

## 1. Prinsip dependency

C4-AWG adalah paket instruksi dan referensi. Tidak ada Python package, API, database, MCP server, atau layanan berbayar yang wajib diinstal untuk fungsi inti.

Ketergantungan utamanya adalah **file konteks**:
- skill instruction;
- canonical C4 reference;
- machine-readable policy;
- review/alignment templates.

## 2. Dependency tree

```text
C4_Academic_Writing_System/
├── 00_PRD/
│   └── PRD_C4_Academic_Writing_Governance.md
├── 01_SKILL/
│   └── .agents/
│       └── skills/
│           └── c4-academic-writing/
│               ├── SKILL.md
│               └── references/
│                   └── C4_Academic_Analysis_Vocabulary.md
├── 02_POLICY/
│   └── c4_academic_writing_policy.yaml
├── 03_TEMPLATES/
│   ├── C4_SENTENCE_REVIEW_TEMPLATE.md
│   └── C4_ALIGNMENT_MATRIX.csv
├── 04_CHATGPT/
│   └── CHATGPT_PROJECT_INSTRUCTIONS.md
└── 05_EXAMPLES/
    ├── C4_EXAMPLE_CASES.md
    └── SAMPLE_AUDIT_OUTPUT.md
```

## 3. Required files

| File | Wajib? | Fungsi |
|---|---|---|
| `.agents/skills/c4-academic-writing/SKILL.md` | Ya untuk Codex skill | Instruksi operasional |
| `references/C4_Academic_Analysis_Vocabulary.md` | Ya untuk klasifikasi C4 yang lengkap | Definisi, subproses, bank verba, contoh, sumber |
| `02_POLICY/c4_academic_writing_policy.yaml` | Ya untuk integrasi terstruktur | Aturan yang dapat dibaca mesin |
| `03_TEMPLATES/C4_SENTENCE_REVIEW_TEMPLATE.md` | Direkomendasikan | Format review kalimat |
| `03_TEMPLATES/C4_ALIGNMENT_MATRIX.csv` | Direkomendasikan | Alignment tujuan–metode–evidence–output |
| `00_PRD/PRD_C4_Academic_Writing_Governance.md` | Direkomendasikan untuk maintainer | Spesifikasi lengkap sistem |
| `04_CHATGPT/CHATGPT_PROJECT_INSTRUCTIONS.md` | Ya untuk sesi ChatGPT yang tidak memiliki skill native | Instruksi ringkas lintas sesi |

## 4. Optional dependencies per proyek akademik

Tambahkan bila tersedia, jangan dibuat-buat:

- pedoman penulisan universitas/fakultas;
- template artikel atau proposal;
- author guidelines jurnal target;
- research context handoff;
- daftar keputusan penelitian yang sudah dikonfirmasi;
- data dictionary dan metode penelitian;
- evidence map / bibliography;
- citation style (APA, IEEE, Vancouver, Chicago, atau format institusi);
- profil disiplin (fisika, teknik, ilmu sosial, kedokteran, humaniora, dan lain-lain).

Urutan prioritas saat terjadi konflik:
1. Pedoman wajib institusi/jurnal target untuk format dan kepatuhan.
2. Keputusan penulis dan pembimbing yang terkonfirmasi untuk isi penelitian.
3. Evidence primer dan sumber akademik.
4. C4-AWG untuk ketepatan operasi kognitif dan alignment.
5. Preferensi gaya penulis.

C4-AWG tidak boleh menggantikan aturan institusi atau mengubah substansi penelitian.

## 5. Instalasi di Codex

Untuk instalasi per proyek di Windows, jalankan script yang disertakan dari folder paket:

```powershell
.\INSTALL_TO_CODEX_PROJECT.ps1 -ProjectRoot "C:\Users\<user>\Documents\<project>"
```

Script memasang skill ke `<project-root>/.agents/skills/c4-academic-writing/` dan menyalin PRD/policy/templates ke `00_Control/C4_Academic_Writing_Governance/`. Script menolak overwrite jika tujuan sudah ada.

Untuk instalasi global, salin folder `01_SKILL/.agents/skills/c4-academic-writing/` ke `$HOME/.agents/skills/c4-academic-writing/`. Policy/template tetap disimpan di folder governance proyek bila perlu.

Struktur final harus tetap:

```text
c4-academic-writing/
├── SKILL.md
└── references/
    └── C4_Academic_Analysis_Vocabulary.md
```

Lalu buka/reload sesi Codex dan periksa daftar skill. Panggil:

`$c4-academic-writing`

Jangan menganggap skill aktif hanya karena folder telah disalin. Pastikan Codex dapat menemukan dan membaca `SKILL.md`.

Policy YAML dan template dapat tetap di root paket sebagai governance/dependency tambahan. Skill dasar tetap dapat berjalan jika dua file itu tidak ikut dipasang karena aturan inti juga terdapat di `SKILL.md`.

## 6. Penggunaan di ChatGPT

Jika ChatGPT tidak menyediakan pemanggilan skill native:
1. Tambahkan `CHATGPT_PROJECT_INSTRUCTIONS.md` ke Project Instructions atau lampirkan sebagai file project.
2. Lampirkan `C4_Academic_Analysis_Vocabulary.md` ke Project Files.
3. Saat tugas spesifik memerlukan audit formal, lampirkan `c4_academic_writing_policy.yaml` atau template terkait.
4. Jangan mengirim seluruh paket ke setiap prompt. Simpan sebagai konteks proyek dan panggil hanya saat relevan.

## 7. Runtime / software dependencies

```yaml
python_packages: []
node_packages: []
apis: []
databases: []
mcp_servers: []
external_services: []
```

Tidak ada dependency runtime wajib. Markdown dan YAML adalah file konteks, bukan package yang harus di-install.

## 8. Token-efficiency policy

- Baca `SKILL.md` saat skill dipanggil.
- Baca bagian C4 reference yang relevan saja; jangan mengulang 825 baris bank verba pada setiap tugas.
- Gunakan YAML untuk aturan ringkas dan reference Markdown untuk penjelasan.
- Audit secara batch dengan tabel; perluas hanya kasus ambigu/berisiko.
- Untuk naskah panjang, audit bagian bertahap berdasarkan prioritas (rumusan masalah, tujuan, metode, klaim hasil).
- Jangan membuat ringkasan ulang seluruh dokumen jika tidak ada perubahan.

## 9. Versioning and maintenance

- Versi dokumen PRD, skill, policy YAML, dan template harus dinaikkan secara konsisten bila aturan inti berubah.
- Jangan mengubah taksonomi atau status suatu verba hanya berdasarkan intuisi.
- Penambahan verba baru harus mencatat sumber, konteks level, dan bukti penggunaannya.
- Bank verba adalah referensi kandidat, bukan kamus tertutup.
- Setiap revisi harus mempertahankan prinsip "classify the complete action, not the verb alone."
