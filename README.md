# MM Agency Portfolio

Source Python/Jinja2 tái lập [Portfolio public Sites v2](https://mm-agency-portfolio.mm-agency-5947.chatgpt.site/) từ source Sites `6ab10844813b3b9536dbcafeeacca52b20d925cf`. `data/cases.json` chỉ chứa tháng, số gốc và tỷ lệ đã xuất bản. Portfolio dùng logo master MM và Be Vietnam Pro theo [manifest brand 1.0.0](brand/manifest.json).

## Build và preview

Python 3.12 trở lên. Chạy tại root của repo.

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py
python -m http.server 8114 --bind 127.0.0.1 --directory dist
```

Mở `http://127.0.0.1:8114/`. Thư mục `dist/` là đầu ra tĩnh. Bản public tiếp tục chạy trên ChatGPT Sites.

## Liên kết Agency HQ

Nút góc phải **Vào Agency HQ** chỉ hiện khi `HQ_URL` là URL HTTPS hợp lệ và `HQ_ACCESS_VERIFIED=1`. Mặc định để trống hai biến. Khi E xác nhận cổng truy cập trên đúng URL pilot, dùng URL đó để dựng candidate và kiểm điều hướng trước khi phát hành. Portfolio chỉ đưa người xem đến HQ. Google login và phân quyền được kiểm ở server HQ.

Để ẩn nút khi cần rollback, bỏ hai biến rồi build lại. Nếu cần khôi phục cả trang, dùng bản Sites v2 đã được xác minh ở SHA phía trên.
