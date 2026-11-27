# AGENTS.md — mm-agency-portfolio

Repo này là **site portfolio công khai** của MM Agency. Mọi thứ trong repo (mã, nội dung, lịch sử commit) đều có thể bị người ngoài đọc. Hãy viết và commit với giả định đó.

## Mục tiêu

- Giới thiệu MM Agency: hai gói khởi điểm, quy trình làm việc, nguyên tắc đo lường.
- Hiển thị case study **chỉ khi đã có sự đồng ý của khách**.
- Là một site tĩnh, độc lập, dễ bảo trì.

## Stack

- Python + Jinja2, static site generator (SSG).
- Build ra thư mục output, deploy lên GitHub Pages bằng GitHub Actions.
- Logo MM chính thức được **copy vào repo này** (thư mục assets), không tham chiếu từ repo khác.

## Quy tắc cứng

1. **Độc lập hoàn toàn.** Không import mã từ repo HQ, không dùng Google Sheets, không dùng chung secrets, không tham chiếu đường dẫn hay tài liệu nội bộ.
2. **Không có secrets.** Không commit key, token, credentials, file `.env`, hay đường dẫn máy cá nhân.
3. **Không bịa.** Không tạo case giả, không dùng số liệu mock/demo, không viết lời hứa vượt quá những gì nguồn nội dung cho phép.
4. **Không thêm gì ngoài phạm vi.** Không dùng `git add .`; chỉ add đúng các file đã thay đổi có chủ đích. Nếu `git status` hiện file lạ thì không add.
5. **Chưa chắc thì hỏi.** Nếu không rõ một thông tin có được công khai hay không, **mặc định là không đưa lên**.

## Nội dung được phép công khai

- Hai gói khởi điểm: F&B (một địa điểm) và Ecommerce (một shop, một sàn).
- Quy trình làm việc: discovery → dữ liệu → insight → scope → proposal.
- Nguyên tắc đo lường: nêu rõ kỳ dữ liệu, attribution, và không hứa kết quả.
- Các lời hứa trên site không được vượt quá nguồn. Ghi rõ đây là hướng làm việc, **chưa phải gói bán đã duyệt và chưa cam kết số đầu ra**.

## Nội dung KHÔNG được đưa lên

- Phân vai và tên nhân sự nội bộ (trừ khi người đó đã đồng ý).
- Giờ công, costing, giá, pipeline bán hàng, mục tiêu doanh số.
- Link Google Sheet hoặc bất kỳ tài liệu nội bộ nào.
- Tên khách hàng, tên shop/quán, số liệu của khách, khi chưa có consent.

## Case study

- Dữ liệu nằm ở `data/cases.json`, có schema riêng.
- **Chỉ render case có `consent.given=true`**, kèm người cho phép, ngày, và phạm vi cho phép.
- Mỗi chỉ số phải có: kỳ dữ liệu, định nghĩa, attribution window, nguồn.
- Cấm: gọi ROAS là lợi nhuận; so sánh số MTD với cả tháng; claim uplift không có căn cứ; nhận phần việc MM không làm.
- Khi chưa có case nào được xác nhận: hiển thị "đang chuẩn bị" hoặc ẩn mục. Không dùng số mock/demo.
- Số liệu không tự động chuyển từ nơi khác sang. Từng case do chủ repo chọn và xin phép khách trước.

## Nút "Vào HQ"

- URL lấy từ biến `HQ_URL` tại thời điểm build. Nếu trống thì **ẩn nút**.
- Đây là liên kết duy nhất giữa portfolio và HQ.

## Kiểm tra trước khi xuất bản

Build phải thất bại (hoặc test phải chặn) khi:

- Xuất hiện tên khách không nằm trong danh sách đã có consent.
- Xuất hiện chuỗi nhạy cảm (ví dụ `credentials`, `private_key`, `mock`, `demo`).
- Có số liệu không nằm trong `data/cases.json`.

Trước mỗi lần push lên nhánh chính, đọc lại phần nội dung thay đổi như một người lạ: có thứ gì không nên công khai không?

## Cách làm việc

- Thay đổi nhỏ, commit rõ ràng, thông điệp commit ngắn gọn (ví dụ `docs: ...`, `feat: ...`, `fix: ...`).
- Báo cáo cuối phiên ngắn gọn, chia rõ: **đã hoàn thành / chưa hoàn thành / chưa xác nhận**. Việc chưa kiểm chứng thực tế thì ghi là chưa xác nhận.
