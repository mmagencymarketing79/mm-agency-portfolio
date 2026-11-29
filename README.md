# MM Agency Portfolio

Trang portfolio công khai tĩnh của MM Agency. Bản tái lập giữ nội dung, case, ảnh, font, màu và anchor của [Portfolio v1 đã phát hành](https://mm-agency-portfolio.mm-agency-5947.chatgpt.site/). Baseline Sites là `e217ddcf041ebc0ff468b3c38a1e72de53221122`.

## Dựng và xem cục bộ

Yêu cầu Python 3.12 trở lên.

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py
python -m http.server 8114 --bind 127.0.0.1 --directory dist
```

Dùng `http://127.0.0.1:8114/` cho preview cục bộ. `dist/` là đầu ra tĩnh duy nhất để host. `data/` chỉ có trường phục vụ bản phát hành. Các số liệu trong `data/cases.json` là dữ kiện toàn Fanpage đã xuất hiện ở v1, giữ nguyên kỳ và phạm vi khi build lại.

## Liên kết Agency HQ

Mặc định `HQ_URL` trống và nav ẩn liên kết. Chỉ cấu hình `HQ_URL` khi đã có URL HTTPS chính thức đi qua cổng kiểm quyền của HQ. Sau khi người vận hành đối chiếu đầy đủ quyền ở backend, đặt `HQ_ACCESS_VERIFIED=1` cùng `HQ_URL` rồi build lại. Biến này ghi nhận đã kiểm, còn Google sign-in và phân quyền được thực hiện tại HQ. Build từ chối URL local, URL có thông tin đăng nhập, query, fragment hoặc cổng ngoài 443.

Để ẩn liên kết, bỏ hai biến và build lại. Khi cần quay lại bản đã phát hành, dùng bản Sites v1 đang chạy hoặc khôi phục cùng phiên bản tĩnh đã duyệt theo quy trình phát hành.

## Tài sản thương hiệu

[Manifest v1.0.0](brand/manifest.json) liệt kê token/màu, biến thể logo, quyền dùng, hồ sơ font theo kênh và SHA-256. Logo ngang đỏ trong site trùng byte với master. Portfolio giữ Be Vietnam Pro kèm OFL. Gói template nhận diện chung tham chiếu Arial/Helvetica. CSS tương thích của site nằm trong `assets/brand.css` để tái lập bản v1. Token nguồn dùng khi tích hợp nằm trong `brand/tokens/`.
