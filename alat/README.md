# Alat tutup lengan host

Gaya yang diluluskan: **emoji ❤️ hati merah** menutup lengan (pergelangan hingga siku).

## Keperluan
```
pip install mediapipe opencv-python-headless pillow numpy
apt-get install -y libegl1 libgles2 ffmpeg fonts-noto-color-emoji
curl -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```
Ubah laluan `hand_landmarker.task` dan `sys.path` dalam `love_video.py` ikut lokasi fail.

## Guna
```
python3 love_video.py VIDEO_ASAL.MOV OUTPUT.mp4 MULA_SAAT TEMPOH_SAAT
```
Fail `OUTPUT.mp4.qa.tsv` menyenaraikan saat yang patut disemak manual. `left=` bermaksud masih ada kulit lengan terdedah. `nohand_skin=` bermaksud tangan tak dikesan tapi ada kulit di tepi frame; biasanya itu hanya jari.

- `cover.py`: fungsi emoji, topeng kulit dan topeng lengan
- `love_video.py`: proses video dengan hati merah (gaya utama)
- `hs_video.py`, `thumbhs.py`: percubaan handsock thumb-hole (tidak digunakan)
