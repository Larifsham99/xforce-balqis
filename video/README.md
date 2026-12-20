# Video Mitsubishi Xforce: Urban vs Ultimate

Video dipecahkan kepada bahagian ~2 minit kerana GitHub tidak terima fail melebihi 100 MB. Bahagian dipotong tanpa kehilangan kualiti.

## `hati_merah/`: VERSI UTAMA untuk episod
Lengan host dah ditutup dengan emoji ❤️ hati merah. **Guna folder ini untuk potong episod.**

## `asal/`: video asal (tanpa edit)
Simpanan sahaja. Jangan guna terus untuk muat naik kerana lengan host terdedah.

Nama fail menunjukkan julat minit dalam video penuh, contohnya `bahagian2_02-00_hingga_04-06`. Masa dalam `transkrip_xforce_urban_vs_ultimate.md` dan `skrip_siri_xforce_urban.md` merujuk kepada video penuh.

## Cantum semula jadi satu video penuh
```
cd video/hati_merah
ls hati_merah_bahagian*.mp4 | sort | sed "s/^/file '/; s/$/'/" > senarai.txt
ffmpeg -f concat -safe 0 -i senarai.txt -c copy xforce_hati_merah_penuh.mp4
```

## Potong satu episod (contoh EP 1: minit 00:00–00:57)
```
ffmpeg -ss 0 -t 57 -i video/hati_merah/hati_merah_bahagian1_00-00_hingga_02-00.mp4 -c:v libx264 -crf 18 -c:a aac EP1.mp4
```
