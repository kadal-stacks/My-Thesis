# Draf Proposal Skripsi Bab I–III v0.2

**Judul kerja:** Meteorologi Informed Soft Sensor untuk Deteksi Gangguan Sensor Temperatur AWS  
**Mahasiswa:** Muhammad Farhan — 2306161063  
**Program:** Sarjana Fisika, Universitas Indonesia  
**Status:** Draf awal; pertanyaan, metode, dan istilah tetap bersyarat pada audit dataset dan persetujuan pembimbing.

<!-- MAIN_BODY_START -->

## BAB I. PENDAHULUAN

### 1.1 Latar Belakang

Automatic Weather Station (AWS) mengukur beberapa besaran meteorologi secara otomatis dan berurutan. Nilai yang tercatat kemudian digunakan untuk analisis cuaca, iklim, dan layanan meteorologi. Kegunaan analisis tersebut bergantung pada mutu pengukuran, termasuk keadaan sensor, pencatatan waktu, transmisi, dan prosedur kendali mutu. Pedoman WMO-No. 8 memuat panduan untuk pengamatan dan pengelolaan mutu sistem observasi. Menurut laman WMO yang ditinjau pada 16 November 2026, edisi provisional 2026 telah diserahkan untuk persetujuan INFCOM-4 yang berlangsung pada 23–27 November 2026. Status keputusan pada tanggal draf ini (27 November 2026) belum dikonfirmasi dari laman tersebut; edisi yang berlaku perlu diperiksa kembali sebelum metode ditetapkan (World Meteorological Organization [WMO], 2026).

Penelitian ini memusatkan perhatian pada kanal temperatur udara AWS. Pemeriksaan rentang, laju perubahan, nilai tetap, atau konsistensi antarkanal dapat memberi tanda awal bahwa suatu nilai perlu ditinjau. Namun, tanda anomali tidak dengan sendirinya menunjukkan bahwa sensor fisik rusak. Perubahan cuaca yang sah, perbedaan mikroklimat, respons termal sensor, gangguan kanal pendukung, dan kesalahan model dapat menghasilkan pola serupa. Penentuan kondisi sensor memerlukan pembanding yang independen serta informasi mengenai pemeliharaan, kalibrasi, atau pemeriksaan teknisi.

Sejumlah studi telah membahas estimasi atau deteksi kesalahan pada pengamatan AWS, tetapi tujuan dan ketergantungan masukannya berbeda-beda. Wicaksana et al. (2022) membandingkan ARIMA dan MLP untuk mengestimasi temperatur AWS Serang, terutama sebagai dukungan kontinuitas data ketika sensor diperbaiki atau diganti. Rekaman bukti yang telah dikurasi menunjukkan bahwa ARIMA memakai satu deret temperatur, sedangkan MLP memakai temperatur dan variabel AWS lain dengan nilai tertunda; rancangan MLP tersebut tetap memasukkan riwayat kanal temperatur yang sedang dinilai. Nilai RMSE ARIMA yang dilaporkan berkisar 0,105–0,119 °C pada skenario yang dicatat, tetapi performa prediksi tersebut tidak membuktikan bahwa model dapat menjadi pembanding independen untuk mendiagnosis kanal temperatur yang sama (Wicaksana et al., 2022).

Studi AWS lain berfokus pada deteksi kesalahan. Santoso et al. (2023) melaporkan model LSTM untuk pemantauan beberapa sensor AWS, sementara Llugsi et al. (2022) menggunakan deret waktu dari dua stasiun berkorelasi bersama stasiun yang sedang dianalisis untuk menghasilkan prakiraan temperatur 24 jam. Abstrak penerbit tidak cukup untuk memastikan apakah masing-masing rancangan mengecualikan riwayat kanal target, bagaimana label kesalahan dibentuk, atau apakah fault dikonfirmasi melalui pemeriksaan independen. Firdaus et al. (2026) secara langsung melaporkan penggunaan *soft sensor* LSTM untuk memperkirakan nilai AWS berikutnya dan menggunakan selisih pengamatan–estimasi sebagai residual; ambang persentil digunakan untuk lonjakan dan CUSUM untuk drift. Akan tetapi, abstrak penerbit tidak menetapkan apakah riwayat temperatur target dikeluarkan dari masukan atau bagaimana setiap anomali diverifikasi. Temuan ini menunjukkan bahwa pemantauan residual pada AWS telah dibahas dalam penelitian terdahulu; draf ini tidak menganggap residual AWS sebagai hal yang belum pernah diteliti.

Agar estimasi dapat menjadi pembanding ketika sensor temperatur sedang diuji, nilai estimasi perlu dibentuk dari masukan yang independen dari kanal target. Jika riwayat temperatur yang mungkin bias ikut digunakan, kesalahan yang bertahan dapat masuk ke prediksi dan mengecilkan residual. Ketergantungan tidak hanya muncul dari temperatur yang dimasukkan secara langsung. Variabel turunan, seperti titik embun yang dihitung dari temperatur dan kelembapan relatif kanal yang sama, juga dapat membawa informasi target secara sirkular.

Hubungan meteorologi dapat membatasi estimasi, tetapi tidak semua kumpulan kanal cukup untuk menentukan temperatur. Kelembapan relatif berhubungan dengan tekanan uap aktual dan tekanan uap jenuh pada temperatur udara. Jika titik embun diukur secara independen, pasangan titik embun dan kelembapan relatif dapat menyediakan informasi tambahan untuk menyelesaikan temperatur melalui persamaan tekanan uap jenuh. Sebaliknya, kelembapan relatif dan tekanan udara saja tidak secara umum menentukan temperatur secara unik. Kelayakan hubungan tersebut bergantung pada asal setiap kanal, akurasi sensor, rentang temperatur, fase air atau es, tekanan, dan formulasi tekanan uap jenuh yang dipilih. Kajian fisika meteorologi dan postprocessing prakiraan menunjukkan bahwa kendala analitik dapat dimasukkan ke pembelajaran, tetapi konfigurasi yang memakai temperatur prakiraan sebagai prediktor bukan bukti bahwa temperatur sensor dapat diperkirakan secara independen dari kanal yang sedang diuji (Zanetta et al., 2023).

*Soft sensor* atau *virtual sensor* memperkirakan besaran yang tidak dihasilkan secara langsung oleh sensor sasaran dengan memakai pengukuran lain dan hubungan proses. Dalam diagnosis sensor HVAC, Nie et al. (2023) membedakan estimator diagnosis yang mengecualikan sensor sasaran dari model akomodasi yang menggunakan riwayat sensor untuk mengganti pembacaannya. Perbedaan ini relevan bagi AWS: estimasi independen untuk pemeriksaan sensor memiliki struktur masukan yang berbeda dari rekonstruksi data setelah sensor gagal. Studi Mattera et al. (2018) pada unit ventilasi juga menunjukkan penggunaan *virtual sensor* untuk membandingkan nilai antarvariabel, tetapi sebagian model ARMAX memasukkan temperatur sasaran sebagai variabel endogen. Hasil HVAC dan ventilasi memberi analogi metodologis, bukan bukti bahwa model yang sama berlaku pada atmosfer terbuka.

Residual awal dapat ditulis sebagai selisih antara pembacaan sensor dan estimasi virtual:

$$
r_t = T_{\mathrm{sensor},t} - \widehat{T}_t
$$

Residual yang besar menandakan ketidaksesuaian antara dua besaran, bukan bukti tunggal bahwa sensor fisik mengalami fault. Residual juga dapat membesar akibat cuaca ekstrem, bias model, perubahan lokasi atau elevasi, kesalahan kanal pendukung, atau ketidakpastian pengukuran. Studi AWS terbaru menunjukkan bahwa metode ambang untuk lonjakan dan metode akumulasi seperti CUSUM dapat menghasilkan perilaku alarm yang berbeda menurut periode evaluasi; karena itu, ambang dan metrik harus dinilai pada data uji yang tidak digunakan untuk memilih model atau ambang (Firdaus et al., 2026).

Masalah penelitian yang muncul bukan sekadar memilih arsitektur pembelajaran. Pertama, variabel yang benar-benar tersedia harus cukup informatif untuk mengestimasi temperatur tanpa memakai kanal target. Kedua, hubungan fisis yang dimasukkan ke proses pembelajaran harus berlaku pada variabel, satuan, rentang, dan kondisi pengukuran dataset. Ketiga, manfaat residual untuk penapisan atau deteksi harus dinilai terhadap bukti kondisi sensor yang independen. Jika dataset tidak memiliki masukan independen atau label kondisi sensor, penelitian tidak boleh menyimpulkan kemampuan deteksi fault hanya dari besarnya residual.

Atas dasar itu, penelitian ini diarahkan untuk mengaudit masukan meteorologi yang tersedia, membandingkan baseline yang sederhana, dan menguji apakah kendala meteorologi yang dapat dipertanggungjawabkan memperbaiki estimasi temperatur. Evaluasi residual akan dipisahkan dari evaluasi akurasi estimasi dan hanya disebut deteksi fault apabila tersedia label atau verifikasi independen. Posisi kebaruan masih sementara karena studi AWS yang relevan telah ada, dan penelusuran akhir terhadap artikel terbaru masih diperlukan.

### 1.2 Rumusan Masalah

1. Variabel meteorologi independen apa yang tersedia dan cukup informatif untuk mengestimasi temperatur udara AWS tanpa menggunakan kanal temperatur yang sedang diperiksa?
2. Hubungan meteorologi atau termodinamika apa yang dapat diformulasikan menjadi kendala yang valid, berdimensi konsisten, dan bergantung pada keluaran model sehingga dapat digunakan dalam pelatihan?
3. Bagaimana akurasi dan konsistensi fisis estimator target-eksklusif dibandingkan dengan baseline sederhana, dan dalam kondisi apa residualnya berguna untuk menandai anomali atau gangguan sensor?
4. Jika label fault independen tidak tersedia, sejauh mana ketidaksesuaian antara pembacaan sensor dan estimasi virtual dapat dilaporkan tanpa menyebutnya sebagai diagnosis kerusakan?

### 1.3 Tujuan Penelitian

1. Mengaudit kanal, satuan, asal pengukuran, sinkronisasi, periode, dan status mutu data AWS yang akan digunakan.
2. Menentukan apakah tersedia kombinasi masukan meteorologi independen yang layak untuk mengestimasi temperatur target tanpa kebocoran dari kanal yang diuji.
3. Menyusun baseline fisik apabila variabel dan asumsi mendukung, serta baseline berbasis data yang sederhana.
4. Menguji kandidat kendala meteorologi hanya jika persamaan, domain validitas, normalisasi, dan ketergantungannya pada keluaran model dapat dibenarkan.
5. Mengevaluasi kesalahan estimasi dan konsistensi model pada pemisahan waktu atau stasiun yang mencegah kebocoran.
6. Menilai kegunaan residual terhadap label kondisi sensor yang independen, apabila label tersebut tersedia; jika tidak, membatasi hasil pada analisis ketidaksesuaian.

### 1.4 Hipotesis Penelitian

Hipotesis berikut merupakan ekspektasi yang dapat diuji, bukan hasil yang telah diketahui, dan hanya berlaku jika audit menunjukkan bahwa data serta acuan evaluasinya memadai.

1. Pada masukan yang sama dan pemisahan data yang sama, penambahan kendala meteorologi yang valid pada model target-eksklusif diperkirakan menurunkan galat estimasi atau mengurangi pelanggaran hubungan fisis dibandingkan baseline berbasis data tanpa kendala.
2. Pada data dengan status sensor yang diverifikasi secara independen, distribusi residual pada kejadian fault diperkirakan berbeda dari distribusi residual pada kondisi normal. Jika label independen tidak tersedia, hipotesis ini tidak dapat diuji dan residual tidak akan ditafsirkan sebagai konfirmasi fault.

### 1.5 Manfaat Penelitian

Secara ilmiah, penelitian ini dapat memperjelas syarat identifiabilitas temperatur dari masukan meteorologi independen dan menunjukkan apakah hubungan fisis tertentu layak menjadi kendala pembelajaran. Secara metodologis, penelitian ini menempatkan pemeriksaan kebocoran target, pembagian data temporal, dan pemisahan evaluasi estimasi dari evaluasi fault sebagai bagian eksplisit dari desain.

Jika hasilnya mendukung, estimator virtual dapat menjadi salah satu pembanding untuk meninjau konsistensi kanal temperatur AWS. Manfaat operasional tersebut tetap terbatas pada kondisi data, lokasi, sensor, dan validasi yang diuji. Penelitian ini tidak dengan sendirinya menggantikan kalibrasi, inspeksi teknisi, atau prosedur kendali mutu resmi.

### 1.6 Batasan Penelitian

1. Objek utama adalah estimasi temperatur udara pada satu atau lebih kanal AWS yang jumlah dan identitasnya belum diketahui. Rincian stasiun, lokasi, periode, interval pencatatan, instrumen, dan variabel harus diisi setelah akses dataset dikonfirmasi.
2. Kanal temperatur yang sedang diuji dikeluarkan dari semua masukan model pada skenario diagnosis tersebut, termasuk nilai tertunda dan variabel turunan yang memakai kanal itu.
3. Masukan kandidat seperti kelembapan relatif, tekanan, radiasi, angin, titik embun independen, stasiun sekitar, NWP, atau reanalisis hanya digunakan jika benar-benar tersedia, tersinkron, dan asal pengukurannya dapat diperiksa.
4. Model fisis, arsitektur pembelajaran, bentuk residual fisis, bobot loss, ukuran jendela, dan ambang alarm belum ditetapkan. Pemilihannya mengikuti hasil audit data dan bukti fisis.
5. Fault detection, isolasi, klasifikasi, dan penggantian nilai sensor merupakan tujuan yang berbeda. Tahap utama penelitian paling jauh adalah estimasi dan evaluasi indikasi ketidaksesuaian; klaim deteksi fault memerlukan label independen.
6. Data yang dihasilkan oleh skripsi Khalisha Haura Zahra, termasuk jumlah stasiun, periode, instrumen Vaisala HMP155, dan label kerusakannya, tidak diasumsikan sebagai data Farhan.
7. Prediksi pemeliharaan, sisa umur sensor, pembaruan daring, deployment waktu nyata, dan rekonstruksi operasional bukan ruang lingkup inti.
8. Nilai ekstrem meteorologi tidak akan otomatis dihapus sebagai pencilan. Setiap pengecualian perlu alasan pengukuran atau aturan mutu yang terdokumentasi.

### 1.7 Kebaruan Penelitian

Kebaruan absolut belum dapat dinyatakan. Literatur lokal yang telah dikurasi memuat estimasi temperatur AWS yang memakai riwayat temperatur target, model soft sensor HVAC yang membedakan diagnosis target-eksklusif dari akomodasi, serta postprocessing meteorologi dengan kendala fisis. Literatur eksternal yang dapat diverifikasi juga memuat deteksi kesalahan AWS dan pemantauan berbasis residual, termasuk studi Firdaus et al. (2026). Karena itu, penelitian ini tidak mengklaim sebagai metode pertama atau satu-satunya.

Kontribusi potensial yang masih harus diuji adalah evaluasi terarah atas estimator temperatur dengan kanal target dikeluarkan, pemeriksaan asal setiap masukan dan variabel turunannya, perbandingan baseline dengan dan tanpa kendala meteorologi yang valid, serta evaluasi residual terhadap acuan sensor independen. Kontribusi tersebut hanya dapat dipertahankan jika dataset, persamaan, dan verifikasi kondisi sensor mendukungnya serta tinjauan pustaka akhir menunjukkan bahwa kombinasi evaluasi tersebut belum tercakup oleh penelitian terdahulu.

### 1.8 Sistematika Penulisan

Draf proposal ini terdiri atas tiga bab. Bab I menjelaskan latar belakang, rumusan masalah, tujuan, hipotesis, manfaat, batasan, kebaruan sementara, dan sistematika. Bab II membahas pengukuran temperatur AWS, hubungan meteorologi, *soft sensor*, kendala fisis, residual, dan penelitian terkait. Bab III menjelaskan rancangan audit data, pemilihan variabel, baseline, kandidat loss, validasi, dan metrik. Bab hasil, pembahasan, dan kesimpulan tidak ditulis sebelum penelitian dilaksanakan.

## BAB II. TINJAUAN PUSTAKA

### 2.1 Pengukuran Temperatur pada AWS dan Mutu Data

AWS menggabungkan sensor, sistem pencatatan, penanda waktu, dan jalur komunikasi untuk menghasilkan deret pengamatan meteorologi. Ketidakpastian suatu nilai tidak hanya ditentukan oleh karakteristik elemen pengukur, tetapi juga oleh pemasangan, pelindung radiasi, ventilasi, paparan lokasi, kalibrasi, akuisisi, dan penanganan data. Pedoman WMO-No. 8 memberikan konteks untuk pengamatan dan pengelolaan mutu instrumentasi. Laman WMO menyebutkan bahwa edisi provisional 2026 memuat pembaruan sejumlah bab dan diserahkan untuk persetujuan INFCOM-4. Status persetujuan setelah sesi 23–27 November 2026 perlu diperiksa kembali sebelum naskah final (WMO, 2026).

Untuk penelitian ini, audit harus menelusuri identitas sensor temperatur dan sensor pendukung, unit, resolusi, interval pencatatan, zona waktu, status kalibrasi, serta apakah beberapa kanal berasal dari satu probe atau perangkat yang berbeda. Kelembapan relatif dan temperatur yang berasal dari probe gabungan tidak otomatis menjadi dua pengukuran independen. Demikian pula, titik embun yang dihitung oleh logger dari temperatur dan kelembapan relatif dapat membawa kanal target ke dalam masukan model.

### 2.2 Penyimpangan Sensor, Ketidakpastian, dan Verifikasi

Penyimpangan yang mungkin muncul pada deret sensor mencakup nilai hilang, lonjakan, nilai tetap, noise, bias, drift, perubahan respons, kegagalan perangkat, dan gangguan komunikasi. Pola-pola tersebut tidak dapat dipastikan hanya dari bentuk deret waktu. Nilai yang tetap dapat merupakan fault atau kondisi atmosfer yang berubah lambat; lonjakan dapat berupa kesalahan atau perubahan cuaca nyata. Label kondisi idealnya ditautkan pada hasil kalibrasi, catatan pemeliharaan, alarm logger, pemeriksaan teknisi, atau prosedur injeksi fault yang terdokumentasi.

Istilah anomali, fault, failure, dan kesalahan komunikasi perlu dipisahkan. Anomali adalah pengamatan yang berbeda dari pola pembanding; fault adalah kondisi pada komponen atau proses yang menyebabkan perilaku tidak sesuai; failure menunjukkan hilangnya fungsi yang lebih menyeluruh; dan gangguan komunikasi dapat terjadi tanpa kerusakan elemen pengukur. Penelitian ini tidak mengubah sinyal statistik menjadi label kerusakan tanpa acuan eksternal.

### 2.3 Hubungan Meteorologi dan Identifiabilitas Temperatur

Kelembapan relatif didefinisikan melalui perbandingan tekanan uap aktual terhadap tekanan uap jenuh pada temperatur udara:

$$
RH = 100\,\frac{e}{e_s(T)}
$$

dengan \(e\) tekanan uap aktual dan \(e_s(T)\) tekanan uap jenuh pada temperatur \(T\). Karena \(e\) juga bergantung pada kandungan uap air, nilai RH saja tidak menentukan \(T\). Jika titik embun \(T_d\) diukur secara independen, tekanan uap aktual dapat dihubungkan dengan tekanan uap jenuh pada \(T_d\), lalu hubungan tersebut dapat digunakan untuk membatasi \(T\). Penyelesaian numerik itu tetap memerlukan formulasi \(e_s\) yang sesuai, penanganan fase air atau es, domain temperatur, tekanan, serta propagasi ketidakpastian RH dan \(T_d\).

Independensi titik embun harus dibuktikan dari alur instrumen dan pemrosesan. Titik embun hasil perhitungan dari kanal temperatur yang sedang diuji tidak dapat menjadi masukan independen bagi diagnosis temperatur yang sama. Jika independensi atau kecukupan variabel tidak dapat ditunjukkan, hubungan psikrometri tidak boleh diperlakukan sebagai estimator fisik yang menentukan temperatur.

Pendekatan neraca energi dapat menghubungkan temperatur dengan radiasi, pertukaran panas, ventilasi, dan kondisi permukaan, tetapi membutuhkan variabel serta parameter yang sesuai dengan sistem pengukuran. Transfer spasial dari stasiun lain juga memerlukan sinkronisasi dan pertimbangan jarak, elevasi, topografi, serta perbedaan mikroklimat. NWP atau reanalisis dapat menyediakan konteks temperatur yang independen dari sensor lokal, tetapi resolusi, bias model, dan ketidakcocokan skala harus menjadi bagian dari evaluasi.

### 2.4 *Soft Sensor*, *Virtual Sensor*, dan Redundansi Analitik

*Soft sensor* memperkirakan variabel sasaran dari pengukuran lain atau model proses; *virtual sensor* menekankan keluaran estimasi yang dapat dibandingkan dengan pembacaan fisik. Dalam diagnosis, redundansi analitik terbentuk ketika dua jalur yang berbeda memberikan nilai untuk besaran yang sama. Agar pembanding dapat mendeteksi penyimpangan kanal temperatur, jalur virtual tidak boleh bergantung pada nilai yang sama secara langsung maupun tidak langsung.

Nie et al. (2023) memberi contoh pemisahan tujuan pada sistem HVAC: model diagnosis mengestimasi sensor sasaran dengan mengecualikan kanal itu dari masukan, sementara model akomodasi dapat memakai riwayat sensor yang akan diganti. Hal ini menunjukkan bahwa istilah “soft sensor” saja belum menjelaskan independensi masukan. Sumber, target, variabel turunan, dan tujuan penggunaan harus dijelaskan.

Mattera et al. (2018) menggunakan *virtual sensors* untuk mendeteksi atau menganalisis penyimpangan pada unit ventilasi. Salah satu bukti yang dikurasi menunjukkan bahwa model ARMAX tertentu memakai temperatur setelah penukar panas sebagai variabel endogen. Konfigurasi tersebut relevan sebagai contoh bahwa estimator virtual dapat tetap bergantung pada riwayat target. Hasil dari sistem bangunan tidak dapat langsung digeneralisasi ke AWS karena dinamika, forcing, dan geometri sistemnya berbeda.

### 2.5 Pembelajaran Berbasis Data dan Kendala Fisis

Pembelajaran berbasis data memetakan vektor masukan ke estimasi temperatur. Baseline sederhana penting untuk mengetahui apakah model yang lebih rumit memberi manfaat yang terukur. Bila hubungan meteorologi tidak dapat diturunkan dari data secara meyakinkan, istilah “physics-informed” tidak boleh dipakai hanya karena model memiliki penalti tambahan.

Dalam kerangka umum, estimator dapat ditulis sebagai \(\widehat{T}_t=f_\theta(X_{\mathrm{met},t})\). Jika tersedia hubungan fisis \(g(\widehat{T}_t,X_{\mathrm{met},t})=0\) yang valid dan bergantung pada keluaran model, kandidat fungsi objektif dapat berbentuk:

$$
\mathcal{L}_{\mathrm{total}}
=
\mathcal{L}_{\mathrm{data}}
+
\lambda_{\mathrm{phys}}\mathcal{L}_{\mathrm{phys}}
$$

dengan \(\mathcal{L}_{\mathrm{phys}}\) berasal dari residual hubungan yang dinormalisasi secara berdimensi konsisten. Bentuk ini masih konseptual. Persamaan, skala normalisasi, dan bobot \(\lambda_{\mathrm{phys}}\) belum dipilih. Penalti yang hanya dihitung dari nilai masukan tetap tidak memberi gradien terhadap parameter estimator dan karenanya bukan kendala pelatihan model. Terminologi PINN, *physics-informed machine learning*, atau *physics-guided learning* harus mengikuti bentuk matematis yang benar-benar digunakan (Karniadakis et al., 2021; Raissi et al., 2019).

Zanetta et al. (2023) menunjukkan contoh kendala analitik dalam postprocessing temperatur dan kelembapan prakiraan meteorologi. Bukti tersebut mendukung kelayakan umum untuk menggabungkan hubungan fisis dengan model yang dapat dilatih, tetapi tidak langsung mendukung estimator temperatur sensor AWS yang hanya memakai kanal non-target. Dalam bukti yang dikurasi, prediktor mencakup temperatur dari NWP, dan keuntungan pada kondisi ekstrem yang tidak terlihat tidak dapat diasumsikan. Dengan demikian, model Farhan tetap perlu menguji sendiri apakah kendala yang dipilih memperbaiki akurasi, konsistensi, atau keduanya.

### 2.6 Residual dan Kegunaan untuk Deteksi

Residual antara pembacaan sensor dan estimasi virtual dapat memuat informasi redundansi analitik. Residual kecil yang stabil pada kondisi normal dapat membantu menentukan rentang konsistensi. Penyimpangan residual dapat menjadi pemicu tinjauan, tetapi kemampuan membedakan fault dari cuaca atau kesalahan estimator harus dinilai terhadap data acuan.

Setidaknya ada tiga hasil yang perlu dilaporkan terpisah: (1) galat estimasi temperatur pada data evaluasi, (2) frekuensi dan pola ketidaksesuaian residual pada kondisi normal, dan (3) kemampuan residual mengidentifikasi kejadian sensor yang telah diverifikasi secara independen. Jika tidak tersedia status fault, hasil ketiga tidak dapat dihitung; residual hanya dapat dilaporkan sebagai indikator penapisan atau anomali kandidat.

Ambang dapat ditentukan dari distribusi residual normal pada data validasi, bukan dari data uji. Jika residual berubah menurut jam, musim, stasiun, atau rezim cuaca, satu ambang global dapat menghasilkan alarm yang tidak sebanding. Metode seperti kuantil, median dan MAD, atau deteksi akumulasi dapat dibandingkan sebagai kandidat, tetapi pemilihan harus dilakukan sebelum evaluasi akhir dan dengan pemeriksaan alarm palsu. Klaim isolasi sensor memerlukan beberapa jalur virtual yang dependensinya berbeda; satu residual tidak mengidentifikasi kanal mana yang salah.

### 2.7 Penelitian Terkait

#### 2.7.1 Estimasi temperatur dan deteksi pada AWS

Wicaksana et al. (2022) membandingkan ARIMA univariat dan MLP multivariat untuk estimasi temperatur AWS Serang. Rekaman bukti pada halaman 2 dan 4 menunjukkan bahwa ARIMA memakai satu variabel temperatur, sedangkan masukan MLP mencakup temperatur, kelembapan relatif, tekanan, angin, radiasi, dan nilai tertunda. Riwayat temperatur mendominasi varians masukan terpilih yang dilaporkan dalam tabel PCA. Studi tersebut relevan untuk estimasi temperatur dan kontinuitas data, tetapi bukan pembanding independen jika kanal yang sama sedang diperiksa. Validasi yang tercatat dalam bukti kurasi juga memiliki overlap antara data validasi dan pelatihan, sehingga angka performanya tidak boleh diperlakukan sebagai patokan eksternal untuk rancangan evaluasi baru.

Llugsi et al. (2022) melaporkan prakiraan temperatur 24 jam menggunakan data dua stasiun berkorelasi dan stasiun yang dianalisis untuk mendeteksi pembacaan AWS yang salah. Studi ini memperlihatkan nilai konteks spasial dan time series untuk pemeriksaan data, tetapi abstraknya tidak menetapkan independensi dari sejarah temperatur stasiun target ataupun sumber label yang dipakai. Hasilnya mendukung bahwa deteksi kesalahan AWS telah diteliti, bukan bahwa target-eksklusif meteorological soft sensing telah terpecahkan.

Santoso et al. (2023) melaporkan model LSTM per parameter AWS dan evaluasi yang menyertakan data kalibrasi. Karena pembahasan di sini hanya memakai abstrak penerbit, fitur tiap model dan prosedur konfirmasi kesalahan belum dapat dipastikan. Firdaus et al. (2026) melaporkan *soft sensor* untuk temperatur dan kelembapan AWS serta penggunaan residual, ambang persentil untuk lonjakan, dan CUSUM untuk drift. Abstrak menyebut bahwa tingkat alarm palsu dan waktu deteksi CUSUM berubah antarperiode. Studi tersebut merupakan penelitian terdahulu yang langsung relevan bagi pemantauan residual pada AWS, tetapi fitur independen serta sumber dan dasar penetapan label perlu diperiksa melalui naskah penuh sebelum perbandingan metodologis final.

#### 2.7.2 *Soft sensor* lintas domain

Nie et al. (2023) membedakan estimator diagnosis target-eksklusif dari estimator akomodasi yang memakai riwayat sensor. Pembedaan ini membantu merumuskan uji leakage pada AWS. Mattera et al. (2018) menunjukkan bahwa virtual sensor dapat dipakai untuk membandingkan besaran dalam unit ventilasi, sekaligus memperlihatkan bahwa penggunaan histori target dan pemilihan ambang memengaruhi interpretasi. Kedua studi berasal dari HVAC atau ventilasi; mekanisme pertukaran panas, kondisi operasi, dan skala waktunya tidak identik dengan lingkungan meteorologi.

#### 2.7.3 Kendala fisis pada model meteorologi

Zanetta et al. (2023) menggabungkan model pembelajaran dengan kendala analitik pada postprocessing temperatur dan kelembapan prakiraan. Bukti kurasi menunjukkan bahwa formulasi mereka menghubungkan beberapa variabel meteorologi melalui constraint yang dapat didiferensiasikan. Studi ini memberi rujukan metodologis tentang konstruksi penalti, bukan bukti bahwa penambahan penalti selalu meningkatkan generalisasi. Dataset Farhan harus diuji pada rentang waktu dan rezim yang tidak dipakai untuk fitting agar perilaku pada kondisi ekstrem terlihat.

### 2.8 Sintesis dan Posisi Penelitian

Literatur yang dibahas membentuk tiga kelompok. Pertama, studi AWS mengestimasi temperatur atau mendeteksi kesalahan, tetapi rekaman abstrak dan bukti lokal tidak selalu memastikan kanal target dikeluarkan. Kedua, studi HVAC dan ventilasi memberi contoh arsitektur diagnosis yang mengecualikan target atau menggunakan virtual sensor, tetapi domainnya berbeda dari AWS. Ketiga, studi postprocessing meteorologi menguji kendala fisis dalam model, tetapi dapat memakai temperatur NWP sebagai prediktor dan bukan sebagai estimasi independen sensor lokal.

Posisi penelitian yang dapat diuji adalah menilai apakah estimator temperatur target-eksklusif dapat dibentuk dari kanal yang tersedia, apakah relasi meteorologi yang sah dapat memengaruhi pelatihan, dan apakah residual memberi informasi tambahan ketika status sensor memiliki acuan independen. Posisi tersebut bersifat sementara. Satu kandidat artikel AWS tahun 2025 yang muncul dalam penelusuran awal belum diverifikasi metadata dan isinya; kandidat tersebut dan artikel pemantauan berbasis residual tahun 2026 perlu dibandingkan pada tingkat masukan, label, dan validasi sebelum kebaruan final dirumuskan.

## BAB III. METODE PENELITIAN

### 3.1 Rancangan Penelitian

Penelitian dirancang sebagai studi pemodelan dan evaluasi deret waktu meteorologi. Pekerjaan dimulai dengan audit dataset dan asal sensor, dilanjutkan dengan pemeriksaan identifiabilitas, penetapan baseline, pelatihan estimator target-eksklusif, evaluasi kandidat kendala fisis, lalu pengujian residual. Setiap tahap memiliki gerbang keputusan. Jika audit tidak menemukan masukan independen yang cukup, penelitian tidak akan menyamarkan model autoregresif temperatur sebagai sensor virtual independen.

Alur yang diusulkan adalah: (1) verifikasi akses dan metadata sensor; (2) audit mutu serta waktu; (3) pilih masukan independen dan acuan target; (4) evaluasi kecukupan hubungan fisis; (5) bangun baseline; (6) latih kandidat model dengan dan tanpa kendala yang layak; (7) evaluasi pada waktu atau stasiun tertahan; dan (8) nilai residual terhadap label independen jika tersedia.

### 3.2 Data dan Instrumen

Informasi berikut belum tersedia dan harus diisi setelah dataset dikonfirmasi.

- Sumber dan izin data: [nama institusi atau repositori; status akses belum diketahui].
- Jumlah AWS dan identitas stasiun: [belum diketahui].
- Lokasi, koordinat, elevasi, dan karakter lingkungan: [belum diketahui].
- Periode pengamatan, zona waktu, interval pencatatan, dan resolusi: [belum diketahui].
- Kanal dan unit pada setiap stasiun: [belum diketahui].
- Pabrikan, model, tipe transduser, lokasi pemasangan, pelindung, serta respons sensor: [belum diketahui].
- Riwayat kalibrasi, pemeliharaan, alarm logger, komunikasi, dan penggantian sensor: [belum diketahui].
- Label kondisi normal, fault, failure, atau komunikasi: [belum diketahui].
- Asal titik embun atau variabel turunan lainnya: [belum diketahui].
- Tersedianya data stasiun tetangga, NWP, reanalisis, radiasi, angin, atau pengukuran referensi: [belum diketahui].

Tidak ada jumlah sampel, rentang tanggal, instrumen, atau stasiun yang diasumsikan dalam draf ini. Tabel metadata aktual harus dilampirkan setelah audit tanpa mengisi kolom yang belum dapat diverifikasi.

### 3.3 Definisi Target, Masukan, dan Pencegahan Kebocoran

Target utama adalah temperatur terukur pada kanal yang sedang diperiksa, dinyatakan sebagai \(T_{\mathrm{sensor},t}\). Estimator virtual ditulis sebagai:

$$
\widehat{T}_t = f_\theta(X_{\mathrm{indep},t})
$$

dengan \(X_{\mathrm{indep},t}\) hanya berisi pengukuran yang independen dari kanal temperatur target. Untuk skenario diagnosis, nilai temperatur target pada waktu berjalan maupun riwayat tertundanya tidak digunakan sebagai prediktor. Setiap fitur turunan diperiksa sampai ke sumber kanalnya; titik embun dari temperatur dan RH target, misalnya, dikeluarkan.

Daftar masukan akhir mengikuti audit instrumen. Kandidat dapat mencakup RH, tekanan, radiasi, kecepatan angin, titik embun terukur secara independen, stasiun sekitar, NWP, atau reanalisis. Keberadaan sebuah kolom dalam file tidak cukup untuk menjadikannya masukan yang sah. Peneliti perlu memeriksa probe asal, pemrosesan internal logger, ketergantungan pada target, interval sinkronisasi, dan gap data.

Pelatihan terawasi tetap memerlukan nilai acuan untuk \(T\). Jika nilai target berasal dari sensor yang sama, interval pelatihan harus ditetapkan sebagai sehat melalui bukti independen atau asumsi yang dinyatakan dan diuji sensitivitasnya. Tanpa acuan kalibrasi atau periode normal yang dapat dipertanggungjawabkan, galat terhadap sensor tidak dapat ditafsirkan sebagai galat terhadap temperatur sebenarnya.

### 3.4 Audit dan Prapemrosesan Data

Data mentah disimpan tanpa perubahan. Salinan analisis diberi catatan transformasi. Audit awal mencakup tipe data, unit, duplikasi timestamp, urutan waktu, celah, perubahan interval, nilai tidak finite, kanal konstan, dan konsistensi stasiun. Zona waktu dan aturan perubahan waktu harus ditetapkan sebelum penggabungan beberapa sumber.

Nilai hilang, lonjakan, atau nilai ekstrem ditandai terlebih dahulu, bukan otomatis dihapus atau diimputasi. Aturan QC yang sudah ada, status logger, catatan teknisi, dan pemeriksaan domain digunakan untuk membedakan kandidat kesalahan dari variasi cuaca. Jika imputasi diperlukan untuk masukan, model imputasi hanya dipelajari dari bagian pelatihan dan tidak memakai target yang dikeluarkan. Sampel yang tidak layak dipakai dicatat beserta alasan dan jumlahnya.

Untuk penyelarasan kanal, toleransi waktu ditetapkan berdasarkan interval pencatatan dan dinamika instrumen yang sebenarnya. Agregasi, resampling, normalisasi, dan transformasi hanya dihitung dari data pelatihan lalu diterapkan pada validasi dan uji. Proses ini mencegah informasi distribusi uji masuk ke dalam pelatihan.

### 3.5 Evaluasi Kecukupan Fisis

Sebelum memilih persamaan, diagram asal variabel dibuat untuk mengidentifikasi masukan independen dan jalur turunan. Jika tersedia RH dan \(T_d\) yang independen, kandidat estimator berbasis tekanan uap jenuh dapat dievaluasi. Formulasi \(e_s(T)\), fase air atau es, rentang validitas, koreksi tekanan, satuan, dan ketidakpastian harus ditetapkan dari sumber metrologi yang sesuai.

Jika hanya tersedia RH dan tekanan, identifiabilitas temperatur tidak diasumsikan. Jika tersedia radiasi dan angin, model neraca energi hanya dipertimbangkan bila komponen masukan serta asumsi permukaan cukup. Jika beberapa stasiun atau reanalisis tersedia, perbandingan spasial diperlakukan sebagai baseline terpisah dan dievaluasi dengan mempertimbangkan jarak, elevasi, sinkronisasi, dan perbedaan mikroklimat.

Hubungan fisis yang tidak dapat dinyatakan sebagai persamaan atau residu dengan dasar, satuan, domain, serta ketidakpastian yang jelas tidak akan dipaksakan menjadi loss. Hubungan tersebut dapat dilaporkan sebagai aturan QC pascapemrosesan, tetapi tidak disebut sebagai kendala pelatihan.

### 3.6 Baseline Estimator

Jika data memadai, baseline pertama adalah estimator fisik deterministik yang dapat diselesaikan dari masukan independen, beserta analisis ketidakpastiannya. Baseline ini hanya digunakan ketika variabel cukup untuk menentukan temperatur pada domain yang dikaji.

Baseline berbasis data dimulai dari regresi linear atau regresi teraturisasi dengan masukan target-eksklusif. Model nonlinier sederhana dapat ditambahkan apabila audit dan diagnostik residu menunjukkan hubungan yang tidak tertangkap oleh baseline pertama dan jumlah data mendukung evaluasi. Arsitektur, ukuran jendela, dan hiperparameter belum ditetapkan; pemilihannya dilakukan pada bagian pelatihan dan validasi saja.

Perbandingan utama menjaga definisi masukan, jendela waktu, pemisahan data, dan aturan QC tetap sama. Dengan demikian, perbedaan hasil dapat dikaitkan pada perubahan estimator atau kendala, bukan perubahan data yang tidak sebanding.

### 3.7 Kandidat Model dengan Kendala Meteorologi

Kandidat model berbasis data menggunakan:

$$
\widehat{T}_t = f_\theta(X_{\mathrm{indep},t})
$$

Pada interval pelatihan yang ditetapkan sehat, loss data dapat berbentuk galat kuadrat atau galat absolut antara target terukur dan estimasi. Jika hubungan fisis terpilih menghasilkan \(g(\widehat{T}_t,X_{\mathrm{indep},t})\) yang berdimensi konsisten dan bergantung pada keluaran model, kandidat objective adalah:

$$
\mathcal{L}_{\mathrm{data}} =
\frac{1}{N}\sum_{t=1}^{N}
\ell(T_{\mathrm{sensor},t},\widehat{T}_t)
$$

$$
\mathcal{L}_{\mathrm{phys}} =
\frac{1}{N}\sum_{t=1}^{N}
\left(
\frac{g(\widehat{T}_t,X_{\mathrm{indep},t})}{s_g}
\right)^2
$$

$$
\mathcal{L}_{\mathrm{total}} =
\mathcal{L}_{\mathrm{data}}
+
\lambda_{\mathrm{phys}}\mathcal{L}_{\mathrm{phys}}
$$

dengan \(s_g\) skala normalisasi yang ditetapkan dari definisi fisis atau bagian pelatihan. Bentuk, normalisasi, dan bobot belum final. Bobot dipilih pada validasi dan diuji sensitivitasnya. Jika \(g\) tidak bergantung pada keluaran atau parameter model, komponen itu tidak memberi gradien pelatihan dan tidak digunakan sebagai loss. Dalam kondisi tersebut, hubungan hanya dapat dipakai sebagai diagnostik pascapelatihan.

Model disebut *physics-informed* hanya apabila kendala fisis benar-benar masuk ke objective dan memengaruhi pembaruan parameter. Jika pengetahuan meteorologi hanya dipakai saat memilih variabel atau memeriksa keluaran, istilah *meteorology-informed* atau *physics-guided* mungkin lebih tepat.

### 3.8 Pelatihan, Validasi, dan Pengujian

Pemisahan utama dilakukan menurut waktu dengan blok periode yang berurutan, sehingga observasi masa depan tidak masuk ke pelatihan model untuk memprediksi masa lalu. Batas tanggal ditetapkan setelah rentang data diketahui dan mempertimbangkan musim, rezim cuaca, ketersediaan label, serta jumlah kejadian. Pemisahan acak per baris tidak digunakan untuk deret waktu yang saling berkorelasi.

Jika tersedia beberapa AWS dan jumlahnya memadai, pengujian tambahan menahan satu stasiun atau kelompok stasiun untuk mengukur generalisasi spasial. Seluruh jendela yang tumpang tindih dari satu interval harus tetap berada dalam bagian data yang sama. Pemilihan fitur, normalisasi, hiperparameter, dan ambang alarm tidak menggunakan set uji.

Data pelatihan yang dianggap sehat perlu disertai dasar penetapan status. Jika status hanya berasal dari rule QC yang sama dengan kendala model, risiko validasi melingkar harus dibahas dan sumber label alternatif diprioritaskan. Injeksi fault sintetis, jika disetujui setelah instrumen diketahui, hanya menjadi analisis tambahan dan tidak menggantikan label lapangan terverifikasi.

### 3.9 Residual dan Evaluasi Deteksi

Residual didefinisikan sebagai:

$$
r_t = T_{\mathrm{sensor},t}-\widehat{T}_t
$$

Distribusi residual dipelajari pada bagian validasi normal. Kandidat skema alarm dapat membandingkan ambang berbasis kuantil dan ukuran penyebaran yang tahan terhadap pencilan; parameter tidak ditetapkan sebelum data dilihat dan tidak dipilih dari set uji. Jika tersedia ketidakpastian prediksi yang terkalibrasi, residual juga dapat dinilai relatif terhadap ketidakpastian. Jika tidak, nilai residual dilaporkan dalam satuan temperatur tanpa mengklaim skor probabilitas.

Untuk estimasi, metrik utama adalah MAE, RMSE, bias rata-rata, dan distribusi galat menurut waktu, stasiun, serta rezim cuaca. R² hanya dilaporkan sebagai ukuran tambahan dan tidak menggantikan analisis galat dalam satuan °C. Konsistensi fisis dinilai melalui residual atau frekuensi pelanggaran hubungan yang benar-benar dipilih, bukan melalui penalti yang dibuat setelah hasil diketahui.

Metrik fault digunakan hanya jika tersedia label independen. Metrik yang dapat dipertimbangkan meliputi precision, recall, F1, PR-AUC, jumlah alarm palsu per stasiun-hari, recall per kejadian, dan waktu deteksi bila timestamp fault diketahui. Akurasi klasifikasi saja tidak memadai jika kejadian fault jarang. Jika tidak ada label, bagian ini melaporkan pola residual sebagai anomali kandidat dan tidak menyimpulkan keberhasilan deteksi fault.

### 3.10 Analisis Statistik dan Ketidakpastian

Perbandingan model dilakukan pada timestamp atau blok uji yang sama. Karena galat deret waktu berautokorelasi, interval ketidakpastian tidak dihitung dengan menganggap setiap baris independen. Jika ukuran dataset memadai, interval perbedaan metrik dapat diperoleh dengan *block bootstrap* menurut waktu atau stasiun; evaluasi kejadian fault, jika tersedia, dapat melakukan resampling pada tingkat kejadian atau stasiun. Panjang blok dan unit resampling ditetapkan dari frekuensi data, struktur autokorelasi, dan rancangan pengamatan.

Hasil utama mencakup nilai metrik, jumlah observasi yang dinilai, cakupan periode atau stasiun, dan interval ketidakpastian. Jika jumlah kejadian terlalu kecil untuk interval yang stabil, keterbatasan itu dilaporkan. Uji hipotesis formal hanya dilakukan bila desain, jumlah unit independen, dan asumsi uji dapat dipertanggungjawabkan; pemilihan uji tidak didasarkan pada hasil yang sudah dilihat.

### 3.11 Risiko Metodologis dan Rencana Alternatif

Jika tidak ada masukan independen yang cukup, estimasi temperatur target-eksklusif mungkin tidak teridentifikasi. Pilihannya adalah mencari sumber independen yang dapat diakses, seperti pengukuran referensi atau stasiun sekitar, atau mempersempit penelitian menjadi evaluasi kualitas data yang tidak mengklaim estimasi temperatur independen. Jika data berlabel fault tidak tersedia, fokus evaluasi bergeser dari deteksi kerusakan ke analisis konsistensi dan penapisan residual.

Jika persamaan yang dipilih tidak dapat divalidasi pada rentang data, model tanpa kendala tetap menjadi baseline dan kandidat kendala dikeluarkan. Jika kendala memperbaiki konsistensi fisis tetapi memperburuk galat temperatur, trade-off tersebut dilaporkan, bukan disembunyikan dengan pemilihan metrik tunggal. Jika hasil berubah tajam antarstasiun atau musim, ruang generalisasi dibatasi dan kebutuhan pemodelan per rezim dilaporkan sebagai pekerjaan lanjutan, bukan asumsi awal.

### DAFTAR PUSTAKA

Firdaus, M. D., Nugraha, M. R., Putra, M., Sinambela, M., & Susanto, D. (2026). LSTM-Based Soft Sensor for Anomaly Detection in AWS Temperature and Humidity Data. *Jurnal Pendidikan, Sains, Geologi, dan Geofisika (GeoScienceEd Journal), 7*(4), 6122–6128. https://doi.org/10.29303/goescienceed.v7i4.3311

Karniadakis, G. E., Kevrekidis, I. G., Lu, L., Perdikaris, P., Wang, S., & Yang, L. (2021). Physics-informed machine learning. *Nature Reviews Physics, 3*(6), 422–440. https://doi.org/10.1038/s42254-021-00314-5

Llugsi, R., El Yacoubi, S., Fontaine, A., & Lupera, P. (2022). A novel approach for detecting error measurements in a network of automatic weather stations. *International Journal of Parallel, Emergent and Distributed Systems, 37*(4), 425–442. https://doi.org/10.1080/17445760.2021.2022672

Mattera, C. G., Quevedo, J., Escobet, T., Shaker, H. R., & Jradi, M. (2018). A method for fault detection and diagnostics in ventilation units using virtual sensors. *Sensors, 18*(11), 3931. https://doi.org/10.3390/s18113931

Nie, L., Ren, Y., Wu, R., & Tan, M. (2023). Sensor fault diagnosis, isolation, and accommodation for heating, ventilating, and air conditioning systems based on soft sensor. *Actuators, 12*(10), 389. https://doi.org/10.3390/act12100389

Raissi, M., Perdikaris, P., & Karniadakis, G. E. (2019). Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations. *Journal of Computational Physics, 378*, 686–707. https://doi.org/10.1016/j.jcp.2018.10.045

Santoso, B., Ryan, M., Wicaksana, H. S., Ananda, N., Budiawan, I., Mukhlish, F., & Kurniadi, D. (2023). Predictive maintenance automatic weather station sensor error detection using long short-term memory. *Ultima Computing: Jurnal Sistem Komputer, 15*(2), 41–51. https://doi.org/10.31937/sk.v15i2.3403

Wicaksana, H. S., Ananda, N., Budiawan, I., Santoso, B., Handoko, R., Maulana, A. I., Suciarti, & Utoro, A. (2022). Air temperature sensor estimation on automatic weather station using ARIMA and MLP: Case study on AWS Serang. *Ultimatics: Jurnal Teknik Informatika, 14*(2), 103–110. https://doi.org/10.31937/ti.v14i2.2865

World Meteorological Organization. (2026). *Provisional 2026 edition of the Guide to Instruments and Methods of Observation (WMO-No. 8).* https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/instruments-and-methods-of-observation-programme-imop/guide-instruments-and-methods-of-observation-wmo-no-8-0/provisional-2026-edition-of-guide-instruments-and-methods-of-observation-wmo-no8

Zanetta, F., Nerini, D., Beucler, T., & Liniger, M. A. (2023). Physics-constrained deep learning postprocessing of temperature and humidity. *Artificial Intelligence for the Earth Systems, 2*(4), e220089. https://doi.org/10.1175/AIES-D-22-0089.1

