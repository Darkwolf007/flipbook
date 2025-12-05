# Video Frame Extractor & A4 Page Compiler

This project converts a video into individual frames and arranges those frames into **A4-sized printable pages**. Each page contains 8 frames, bordered and numbered. The final output is also available as a downloadable ZIP file.

---

## 📌 What the Script Does

### 1. Extract Video Frames
- Uses OpenCV to read the video.
- Saves each frame into the `frames/` folder.
- Frame filenames follow:
  - `frame_0000.png`, `frame_0001.png`, ...

---

## 🖨️ 2. Create A4 Printable Pages
- Loads frames from `frames/`.
- Places **8 frames per A4 page** (2 columns × 4 rows).
- Each frame includes:
  - A thin black border  
  - A frame number in the bottom-left corner  
- Pages are saved in:
  - `compiled_pages_a4_portrait_bordered/`

---

## 🗜️ 3. Export Compiled Pages as ZIP
- All A4 pages are zipped into:
  - `compiled_pages_a4_portrait_bordered.zip`
- ZIP download is triggered automatically when running in Google Colab.

---

## 📦 Requirements

Install required libraries:

```bash
pip install opencv-python
pip install Pillow
