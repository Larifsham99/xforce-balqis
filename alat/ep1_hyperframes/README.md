# EP 1 (HyperFrames)

Aliran kerja yang menghasilkan `episod/EP1_preview_hyperframes.mp4`:

1. `tr.py`: transkrip 62 saat pertama (faster-whisper large-v3, bahasa Melayu), masa setiap perkataan → `words.json`
2. `cut.py`: potong ikut `seg.json` (buang jeda senyap, "Tunjuk macam mana eh… Nampak tak eh?", "Okey", ulangan), kurangkan bunyi angin, loudness -14 LUFS → `assets/base.mp4`
   - Ayat "Ultimate dia ada spoiler macam ni" guna visual syot spoiler (30.15s) kerana kamera asal sedang pan ke kereta lain.
3. `track.py`: tracking box OpenCV CSRT (tulisan XFORCE, bonet Urban, spoiler) → `tracks.json`
4. `gen.py`: jana `episod/ep1_hyperframes/index.html` (kapsyen ikut perkataan, kotak tracking, hook, label BEZA #1/#2, kad rumusan + CTA, kesan bunyi)
5. Render: `cd episod/ep1_hyperframes && npx hyperframes@0.10.57 render -o EP1.mp4 -q standard`

Zon selamat TikTok (1080×1920) yang dipatuhi: atas 210px, bawah 480px, kanan 120px dibiarkan kosong daripada teks.

## Konsep C (dipilih): tracking licin
- `track2.py`: tracking optical flow (Lucas-Kanade + transformasi tegar RANSAC), lebih stabil daripada CSRT → `tracks2.json`
- `smooth.py`: licinkan kedudukan (Gaussian σ=2.5 bingkai) dan saiz (σ=10) → `tracks_s.json`
- `python3 gen.py c` jana `episod/ep1_hyperframes_konsepC/index.html`. Label kotak diletak berasingan dan dihadkan dalam zon selamat TikTok HyperFrames (y 288–1248, x 120–888; x ≤780 bawah y 840).
- Render: gantikan symlink `assets` dengan salinan sebenar dahulu (server render tak ikut symlink).
