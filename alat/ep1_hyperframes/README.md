# EP 1 (HyperFrames)

Aliran kerja yang menghasilkan `episod/EP1_preview_hyperframes.mp4`:

1. `tr.py`: transkrip 62 saat pertama (faster-whisper large-v3, bahasa Melayu), masa setiap perkataan → `words.json`
2. `cut.py`: potong ikut `seg.json` (buang jeda senyap, "Tunjuk macam mana eh… Nampak tak eh?", "Okey", ulangan), kurangkan bunyi angin, loudness -14 LUFS → `assets/base.mp4`
   - Ayat "Ultimate dia ada spoiler macam ni" guna visual syot spoiler (30.15s) kerana kamera asal sedang pan ke kereta lain.
3. `track.py`: tracking box OpenCV CSRT (tulisan XFORCE, bonet Urban, spoiler) → `tracks.json`
4. `gen.py`: jana `episod/ep1_hyperframes/index.html` (kapsyen ikut perkataan, kotak tracking, hook, label BEZA #1/#2, kad rumusan + CTA, kesan bunyi)
5. Render: `cd episod/ep1_hyperframes && npx hyperframes@0.10.57 render -o EP1.mp4 -q standard`

Zon selamat TikTok (1080×1920) yang dipatuhi: atas 210px, bawah 480px, kanan 120px dibiarkan kosong daripada teks.
