# DIPO Diesel website: sumber dan cara update

Website statis (HTML/CSS/JS), tanpa database dan tanpa server. Halaman dibuat otomatis dari data produk.

## Struktur
- `data/products.json`: data produk (sumber katalog). `data/distributors.json`: daftar distributor (awalnya kosong).
- `site.json`: nomor WhatsApp, email, alamat, social media, URL company profile, ID Google Tag Manager / GA4.
- `assets/`: style.css dan app.js. `img/`: logo dan foto produk.
- `build.py`: membuat seluruh website ke folder `out/`.
- `Product_Import_Template.xlsx` + `import_xlsx.py`: update katalog dari Excel.

## Update produk (tanpa coding)
1. Buka `Product_Import_Template.xlsx`. Tambah baris di sheet Products, dan aplikasi kendaraannya di sheet Applications (satu SKU boleh banyak baris aplikasi). Baca sheet Petunjuk.
2. Taruh foto produk di folder `img/` dan tulis nama filenya di kolom Product Image.
3. Jalankan: `python3 import_xlsx.py Product_Import_Template.xlsx` lalu `python3 build.py` (butuh Python 3 dan `pip install openpyxl`).
4. Upload isi folder `out/` ke hosting (GitHub Pages / Vercel / hosting biasa).

## Yang diisi di site.json
- `address`, `instagram`, `linkedin`, `youtube`, `facebook`, `profile_url`: tampil otomatis di footer bila diisi.
- `gtm` (mis. GTM-XXXXXXX) atau `ga4` (mis. G-XXXXXXXXXX): mengaktifkan Google Tag Manager / Analytics.
- Event yang dikirim ke dataLayer: `whatsapp_click`, `product_inquiry`, `request_quotation`, `distributor_registration`, `contact_form`, `find_distributor`, `product_search`, `select_application`. Buat trigger dan conversion Google Ads dari event ini di GTM.

## Distributor
Isi `data/distributors.json`, contoh:
`[{"nama":"PT Contoh Jaya","wa":"6281234567890","wilayah":["Jawa Timur","Surabaya"],"status":"aktif"}]`
Distributor aktif tampil di halaman Distributor Network, dan pesan dari pengunjung di wilayah itu diarahkan ke WhatsApp distributor. Tanpa data, semua pesan ke WhatsApp principal.

## Batasan versi ini
Belum ada admin dashboard, login, atau database. Formulir membuka WhatsApp dengan pesan terisi (belum menyimpan ke server). Untuk kebutuhan di brief tersebut (CMS, lead records, role-based access, backup), diperlukan tahap pengembangan lanjutan, misalnya WordPress atau Next.js + headless CMS.
