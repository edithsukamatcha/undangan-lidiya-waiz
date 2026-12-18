# Undangan Pernikahan Lidiya & Waiz

Website undangan Flask untuk Lidiya dan Waiz. Detail penerima undangan dapat diisi melalui parameter URL `?to=Nama+Tamu`. Tanggal, waktu, lokasi, tautan Maps, dan nama orang tua belum diketahui dan ditandai untuk diinformasikan kemudian. Aplikasi menggunakan SQLite secara lokal dan PostgreSQL melalui `DATABASE_URL` saat di-deploy ke Vercel.

## Struktur proyek

```text
.
├── api/
│   └── index.py          # Aplikasi Flask dan endpoint RSVP serverless
├── data/                 # Database SQLite lokal (dibuat otomatis)
├── static/
│   ├── audio/wedding-music.mp3 # Musik latar
│   ├── css/style.css
│   └── js/script.js
├── templates/
│   └── index.html
├── .gitignore
├── requirements.txt
└── vercel.json
```

## Menjalankan di VS Code

1. Instal Python 3.10+ dan ekstensi Python di VS Code.
2. Buka folder proyek melalui **File → Open Folder**.
3. Buka terminal VS Code dan buat virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   Jika PowerShell menolak aktivasi, jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` pada terminal tersebut, lalu aktifkan kembali.

4. Instal dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Jalankan server:

   ```powershell
   python api/index.py
   ```

6. Buka `http://127.0.0.1:5000/?to=Nama+Tamu`. Ganti `Nama+Tamu` dengan nama penerima; jika parameter `to` tidak diberikan, halaman menampilkan "Tamu Undangan". RSVP akan tersimpan di `data/rsvp.sqlite`.

## Deploy ke Vercel lewat GitHub

1. Buat repository baru di GitHub, lalu push seluruh isi folder proyek ke repository tersebut. Jangan commit `.env` atau kredensial database.
2. Siapkan database PostgreSQL gratis, misalnya project Supabase. Salin connection string PostgreSQL dari dashboard provider. Untuk Supabase, gunakan connection string yang sesuai untuk aplikasi serverless (pooler bila direkomendasikan provider).
3. Buka [Vercel](https://vercel.com), pilih **Add New → Project**, lalu impor repository GitHub.
4. Pada **Project Settings → Environment Variables**, tambahkan:

   - Name: `DATABASE_URL`
   - Value: connection string PostgreSQL dari provider
   - Environment: Production (tambahkan Preview/Development juga jika dibutuhkan)

   Jangan menambahkan tanda kutip pada value. Pastikan string tersebut memiliki SSL sesuai instruksi provider.

5. Deploy. Konfigurasi `vercel.json` mengarahkan semua permintaan ke Flask dan menyertakan template serta aset statis ke serverless function.
6. Uji URL deployment, halaman undangan, form RSVP, dan ucapan setelah submit. Periksa deployment logs bila koneksi database gagal.

Vercel tidak menyediakan filesystem persisten untuk SQLite; karena itu RSVP di production memerlukan `DATABASE_URL`. Tabel `rsvps` dibuat otomatis saat endpoint RSVP pertama kali diakses. Ganti nama, tanggal, alamat acara, dan tautan Maps di `templates/index.html`; samakan tanggal acara di `static/js/script.js` agar hitung mundur sesuai.

Musik latar berada di `static/audio/wedding-music.mp3` dan mulai diputar saat tamu menekan **Buka Undangan**. Browser membatasi pemutaran audio otomatis sebelum ada interaksi pengguna.

## Menyimpan proyek ke GitHub

1. Buat repository baru di GitHub melalui **New repository**. Pilih nama, misalnya `undangan-lidiya-waiz`. Buat repository kosong (jangan tambahkan README, `.gitignore`, atau license) karena file proyek sudah tersedia di folder ini.
2. Buka folder proyek ini di VS Code, lalu pilih **Terminal → New Terminal**.
3. Jika folder ini belum menjadi repository Git, jalankan perintah berikut satu per satu di PowerShell:

   ```powershell
   git init
   git add .
   git commit -m "Buat website undangan Lidiya dan Waiz"
   git branch -M main
   git remote add origin https://github.com/USERNAME/undangan-lidiya-waiz.git
   git push -u origin main
   ```

   Ganti `USERNAME` dengan username GitHub Anda. Saat diminta, masuk ke GitHub atau selesaikan autentikasi di browser.

4. Muat ulang halaman repository GitHub. File proyek sekarang tersimpan di akun Anda.

Untuk perubahan berikutnya, simpan file di VS Code lalu jalankan `git add .`, `git commit -m "Jelaskan perubahan"`, dan `git push`. Jika folder ini sudah memiliki remote Git, jangan jalankan `git init` atau `git remote add origin` lagi; cek dengan `git remote -v`, lalu cukup commit dan push.

## Endpoint RSVP

- `GET /api/rsvps` — mengambil hingga 50 ucapan terbaru.
- `POST /api/rsvps` — menerima JSON dengan `name`, `attendance` (`hadir` atau `tidak_hadir`), dan `wishes`.
