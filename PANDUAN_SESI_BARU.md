# Panduan sambung kerja dalam sesi baharu

## Status projek (kemas kini 20 Dis 2026)

| Perkara | Status | Lokasi |
|---|---|---|
| Transkrip video | ✅ Siap | `transkrip_xforce_urban_vs_ultimate.md` |
| Skrip 11 episod + jadual siaran | ✅ Siap | `skrip_siri_xforce_urban.md` |
| Video lengan ditutup ❤️ hati merah | ✅ Siap | `video/hati_merah/` (4 bahagian) |
| Video asal (tanpa edit) | ✅ Simpanan | `video/asal/` (4 bahagian) |
| EP 1 | ✅ Draf siap | `episod/EP1_boleh_teka_mana_urban.mp4` |
| EP 2 – EP 11 | ⏳ Belum | — |

## Keputusan yang dah dibuat (jangan tanya semula)
- **Lengan host MESTI ditutup** dalam setiap video dengan **emoji ❤️ hati merah** (bersempadan putih). Jangan guna video `asal/` untuk episod.
- Format episod: menegak 720×1280, 30–60 saat. Ada kapsyen automatik di bawah, label "BEZA #…" berlatar merah di atas, dan kad penutup 3 saat dengan soalan komen dan tajuk episod seterusnya.
- Fon: DejaVu Sans Bold. Gaya penuh ada dalam `alat/ep1_potong.py`.
- Muzik latar tidak dimasukkan (pengguna tambah sendiri dalam TikTok/CapCut).

## Arahan untuk ditampal dalam sesi baharu
Salin dan tampal teks ini (tukar nombor episod):

> Baca `PANDUAN_SESI_BARU.md`, `skrip_siri_xforce_urban.md` dan `video/README.md`. Cantum `video/hati_merah/` jadi satu video penuh, kemudian potong **EP 2** ikut skrip, guna gaya yang sama macam `alat/ep1_potong.py`. Simpan dalam `episod/`, commit dan push.

## Nota teknikal untuk Claude
1. **Cantum video dulu.** Masa dalam skrip dan transkrip merujuk kepada video penuh:
   ```
   cd video/hati_merah && ls hati_merah_bahagian*.mp4 | sort | sed "s/^/file '/; s/$/'/" > senarai.txt
   ffmpeg -f concat -safe 0 -i senarai.txt -c copy /tmp/penuh.mp4 && rm senarai.txt
   ```
2. **`alat/ep1_potong.py`** perlukan masa setiap perkataan (`words60.json`) untuk kapsyen. Untuk episod lain, jana semula dengan faster-whisper `large-v3`, bahasa `ms`, `word_timestamps=True`, untuk julat masa episod itu.
   - Pasang: `pip install faster-whisper`
   - Muat turun model: tetapkan `HF_HUB_DISABLE_XET=1` (laluan xet disekat oleh rangkaian sesi)
   - Pustaka `av` mungkin ralat: baca audio sebagai array numpy dari fail WAV 16 kHz mono
3. Ubah laluan (`SP`, `SRC`, `OUT`) dalam skrip ikut lokasi baharu.
4. Fail > 100 MB tak boleh di-push (Git LFS disekat). Pecahkan atau mampatkan.
5. Untuk **video baharu** yang belum ditutup lengan, guna `alat/love_video.py` (lihat `alat/README.md`). Selepas itu semak fail `.qa.tsv`.
