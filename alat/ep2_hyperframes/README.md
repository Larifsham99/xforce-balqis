# EP 2 (HyperFrames, Konsep C): "Urban, tapi gaya Ultimate"

Sumber: `video/hati_merah/hati_merah_bahagian1_00-00_hingga_02-00.mp4` dari 57s (masa dalam skrip relatif kepada 57s).

- `tr.py`: transkrip → `words.json`
- `cut.py` + `seg.json`: ambil ucapan 61.6–85.0s, buang "Lepas tu…", "Original macam ni" (ulangan), "Okay", dan "tak ada tuan lagi kot… dah bertuan". Ayat "Kalau original dia macam ni" guna visual close-up bonet original (73.6s).
- `track.py`: tracking optical flow dengan kawasan jejak tegar (lampu bar, logo) berasingan daripada kotak paparan, supaya pantulan cermin tidak menarik kotak → `tracks2.json`; `smooth.py` → `tracks_s.json`
- `gen.py c`: jana `episod/ep2_hyperframes/index.html`
- Render: `cd episod/ep2_hyperframes && npx hyperframes@0.10.57 render -o EP2.mp4 -q standard`
