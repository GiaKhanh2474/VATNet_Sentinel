# VATNet Sentinel 3.0

VAT invoice network review with a guided demo, network explorer, review queue and human decision log. Python standard library only.

- Online demo: https://vatnet-sentinel.vercel.app (CSV up to 4 MB, Metro 2026 disabled)
- Full version: run it on your computer. No limit on CSV size, rows or companies.

## Chạy trên máy (không giới hạn dung lượng CSV)

1. Cài Python 3.10 trở lên từ https://www.python.org/downloads/ (Windows: tích ô **Add python.exe to PATH**).
2. Tải mã nguồn: bấm **Code → Download ZIP** trên trang GitHub này, hoặc chạy:
   ```
   git clone https://github.com/GiaKhanh2474/VATNet_Sentinel.git
   ```
3. Giải nén, mở thư mục rồi:
   - Windows: bấm đúp `Start_Windows.bat`
   - macOS / Linux: chạy `python3 -B app.py` trong thư mục
4. Trình duyệt tự mở http://127.0.0.1:8765/ . Giữ cửa sổ dòng lệnh mở trong lúc dùng, nhấn Ctrl+C để tắt.
5. Chọn **Import CSV** để nạp file bất kỳ dung lượng nào. Cần ổ đĩa trống khoảng 3 lần dung lượng file. **Analyze Metro 2026** (3 triệu hóa đơn) cần khoảng 2 GB trống.

Nếu cổng 8765 đang bận: `python -B app.py --port 0`.

## Run locally (no CSV size limit)

1. Install Python 3.10 or later.
2. Download the ZIP from **Code → Download ZIP** or clone the repository.
3. Windows: double-click `Start_Windows.bat`. macOS or Linux: run `python3 -B app.py`.
4. Open http://127.0.0.1:8765/ if the browser does not open by itself.
5. Use **Import CSV** for files of any size. Keep free disk space of about three times the file size.

Read `START_HERE.md` for the demonstration walkthrough and `docs/TECHNICAL_NOTES.md` for implementation details. Use only synthetic or authorized, de-identified company data.
