# Kompilasi informatif Urban vs Ultimate (Konsep C)

Satu video yang mengumpul semua fakta Urban vs Ultimate daripada video penuh (7:57).

1. `tr.py`: transkrip word-level (faster-whisper large-v3) daripada `video/hati_merah/*` yang digabungkan → `words.json`
2. `clips.py`: senarai klip informatif (55 klip, bab + fakta; bahagian body kit dibuang), titik potong ikut sempadan perkataan → `clips.json`
3. `cut.py`: potong setiap klip, concat, loudnorm -14 LUFS → `assets/base.mp4`
4. `gen.py` + `style.css`: jana `episod/kompilasi_hyperframes/index.html` (label bab 01–08, 21 kad URBAN vs ULTIMATE dengan lencana SAMA/BEZA, tracking box luaran daripada track EP 1, rumusan, end card)
5. `npx hyperframes check --safe-zone tiktok`, kemudian `npx hyperframes render -q standard`

Segmen muzik radio (≈04:37–05:24) sengaja tidak dimasukkan kerana risiko hak cipta.

Folder `assets/` (base.mp4, fon, gsap, bunyi) tidak di-commit kerana saiz; jana semula dengan `cut.py` dan salin fail lain dari `episod/ep2_hyperframes/assets/`.
