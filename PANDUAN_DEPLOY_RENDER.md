# Panduan demo EpsonCare di Render

Konfigurasi ini menjalankan satu aplikasi Django untuk halaman frontend dan backend, dengan PostgreSQL sebagai database terpisah.

## Sebelum deploy

1. Buat repository GitHub baru dan unggah isi folder proyek ini. Folder `.venv`, `.env`, `db.sqlite3`, serta `staticfiles` tidak perlu diunggah; `.gitignore` sudah mengecualikannya.
2. Di GitHub, pastikan file `render.yaml`, `requirements.txt`, dan `.python-version` ikut terunggah.
3. Jangan pernah mengunggah file `.env` atau menaruh password admin/database ke kode.

## Buat layanan Render

1. Masuk ke Render, pilih **New → Blueprint** dan hubungkan repository GitHub proyek ini.
2. Saat Render meminta nilai environment yang belum diisi, masukkan `DEMO_ADMIN_USERNAME`, `DEMO_ADMIN_EMAIL`, dan `DEMO_ADMIN_PASSWORD`. Gunakan password demo yang kuat dan jangan kirimkan password tersebut di chat.
3. Lanjutkan pembuatan Blueprint. `render.yaml` akan membuat web service Django gratis dan database PostgreSQL gratis.
4. Tunggu build dan deploy selesai. Render akan menjalankan migrasi, mengisi basis pengetahuan pada database kosong, serta membuat akun staf demo.
5. Buka URL `.onrender.com` yang diberikan Render. Halaman login admin tersedia melalui tombol **Login Admin**.

## Batas demo gratis

Web service gratis tidur setelah 15 menit tanpa trafik; kunjungan pertama sesudah tidur dapat menunggu sekitar satu menit. Database PostgreSQL gratis kedaluwarsa setelah 30 hari. Simpan salinan data sebelum tanggal kedaluwarsa jika hasil konsultasi perlu dipertahankan. Ketentuan ini dapat berubah; cek halaman [batas paket gratis Render](https://render.com/docs/free) saat membuat layanan.

## Pengembangan lokal

Secara default, aplikasi memakai SQLite lokal. Jalankan `python manage.py migrate` lalu `python manage.py seed_knowledge` untuk membuat basis pengetahuan lokal. Jika ingin memakai MySQL lokal, atur `DB_ENGINE=mysql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, dan `DB_PORT` melalui environment variables.
