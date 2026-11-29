# MM Agency Portfolio — Team & AI Agent Runbook

**Mục đích:** gửi tài liệu này cho GitHub owner, developer, Marketing, Growth và AI coding agent để nhận repo, chạy local, xử lý ưu tiên và bàn giao bằng Pull Request.

> **Trạng thái quan trọng:** bản site và tài liệu này hiện ở workspace local tại `mm-dl/mm-agency-portfolio-main/`; chưa push lên GitHub. Nếu team clone repo trước khi owner đưa các thay đổi này lên branch, họ sẽ nhận bản cũ và không thấy site/CSP/runbook mới.

## 1. Đọc trước khi làm

Thứ tự ưu tiên tài liệu:

1. [`AGENTS.md`](AGENTS.md) — quy tắc bắt buộc về nội dung công khai, consent, secrets và thao tác Git.
2. [`TEAM_RUNBOOK.md`](TEAM_RUNBOOK.md) — kế hoạch và hướng dẫn chạy trong tài liệu này.
3. [`README.md`](README.md) — hướng dẫn kỹ thuật đầy đủ.
4. [`OWNER_HANDOFF.md`](OWNER_HANDOFF.md) — audit, debate, QC review và kế hoạch theo owner/team.

Nếu có xung đột, `AGENTS.md` là chuẩn. Nếu chưa biết một tên, số liệu, link hoặc nội dung có được công khai không, không đưa lên site; hỏi owner.

## 2. Mục tiêu và phạm vi

- Giới thiệu hai hướng khởi điểm được phép nêu: F&B một địa điểm và Ecommerce một shop/một sàn.
- Trình bày quy trình discovery → dữ liệu → insight → scope → proposal.
- Nêu nguyên tắc đo lường; không hứa kết quả hoặc dựng số/case/testimonial.
- Giữ site tĩnh, độc lập, Python + Jinja2, deploy qua GitHub Pages.
- Quiz chạy trên trình duyệt; không gửi câu trả lời về server.
- Chỉ render case có consent, theo phạm vi consent và với kỳ/định nghĩa/attribution/source rõ ràng.

Không tự thêm analytics, form bên thứ ba, thư viện ngoài, URL liên hệ, giá, KPI, khách hàng hoặc nội dung nội bộ nếu owner chưa duyệt.

## 3. Debate Marketing × Growth × QC — quyết định hiện tại

| Chủ đề | Tranh luận | Quyết định đề xuất | Lý do |
|---|---|---|---|
| Hero và CTA | Marketing muốn định vị rõ; Growth cần hành động trực tiếp; QC chặn claim không có căn cứ | Giữ headline định vị và CTA quiz ngay hero | Dễ hiểu bước tiếp theo mà không hứa kết quả. |
| Case study khi chưa có consent | Marketing thiên về dòng “đang chuẩn bị”; Growth đề nghị ẩn mục; QC yêu cầu chỉ công khai đúng phạm vi consent | Hiện ẩn mục case khi không có case đã duyệt | Không tạo cảm giác có social proof khi chưa có bằng chứng. Owner có thể duyệt đổi thành “đang chuẩn bị”. |
| Thu lead | Marketing tránh form dài/pop-up; Growth ưu tiên quiz và Zalo OA; QC yêu cầu link được duyệt và dữ liệu minh bạch | Quiz client-side, contact URL/email qua env vars | Thuận tiện mà không gửi câu trả lời quiz lên server. |
| Analytics | Growth đề xuất cookieless analytics; Marketing ưu tiên minh bạch; QC chặn script ngoài mặc định | Chưa cài tracker | Chọn sau khi owner duyệt mục đích, dữ liệu, vendor và thông báo quyền riêng tư. |
| Ngôn ngữ | Marketing muốn phần cốt lõi bằng tiếng Anh; Growth ưu tiên tiếng Việt | Tiếng Việt trước; tiếng Anh là quyết định sau | Chưa xác nhận thị trường/người duyệt bản dịch. |
| Urgency | Marketing và QC phản đối scarcity/countdown giả | Không dùng countdown hoặc “còn N slot” khi không có dữ liệu xác thực | Tránh tạo claim sai lệch. |

**Nguyên tắc tổng hợp:** CTA rõ + giải thích quy trình đo lường + consent/guard. Không dùng số liệu, logo, testimonial hoặc sự khẩn cấp không có căn cứ để tăng chuyển đổi.

## 4. Kế hoạch triển khai

### P0 — Owner chốt thông tin công khai

- Cung cấp logo chính thức cùng xác nhận quyền sử dụng.
- Duyệt copy và mô tả gói/quy trình.
- Chọn email, Zalo OA/Page, Messenger Page và HQ URL được phép công khai.
- Duyệt privacy notice cho quiz và cách xử lý thông tin liên hệ.
- Chốt cách ghi người cấp consent; không công khai tên người nếu scope chưa cho phép.

**Hoàn tất khi:** logo/copy/kênh liên hệ được duyệt; không có giá trị placeholder trên production.

### P1 — Engineering/QC gia cố trước production

- Xem các điểm QC mục 6; ưu tiên consent theo từng field và nhận diện tên.
- Rà lại `guards.py` và regression tests trước khi nới allowlist.
- Pin GitHub Actions theo chính sách repo; xác nhận điều khoản dùng secret scanning action với tài khoản tổ chức.
- Chạy CI trên Pull Request và bật branch protection.

**Hoàn tất khi:** PR checks pass, case/guard tests có coverage cho rủi ro đã nêu, branch protection bắt buộc checks.

### P2 — QA và GitHub Pages

- Cấu hình Pages và Repository Variables đã được owner duyệt.
- Kiểm tra desktop/mobile, keyboard, focus, contrast, reduced motion, link, quiz, 404 và canonical/sitemap.
- Xác nhận CSP hoạt động trong browser console; kiểm tra quiz và assets nội bộ.
- Chỉ deploy production sau owner review.

**Hoàn tất khi:** URL Pages production hoạt động, QA checklist và owner approval nằm trong PR.

### P3 — Growth sau khi có tín hiệu thật

- Định nghĩa funnel và baseline trước khi đặt target.
- Ưu tiên UTM/landing theo ngành nếu có nhu cầu đo nguồn lead.
- Chỉ thêm analytics sau khi owner duyệt vendor, mục đích, dữ liệu, thời hạn lưu và privacy notice.
- Làm tiếng Anh khi xác nhận được thị trường và người chịu trách nhiệm nội dung.

## 5. QC: các rủi ro code cần xác nhận/xử lý

Mỗi mục dưới đây nên thành issue/PR có test và output xác nhận.

| Ưu tiên | File/vị trí | Rủi ro | Hướng xử lý |
|---|---|---|---|
| P1 | `guards.py` — `_proper_phrases` | Heuristic tên bắt cụm viết hoa từ hai từ trở lên và bỏ đầu câu; tên một từ hoặc ở đầu câu có thể lọt | Dùng allowlist từ case consent/public terms; thêm test cho tên một từ, đầu câu, dấu câu/entity. |
| P1 | `data/cases.schema.json`, `build.py`, `templates/index.html` | Người cấp consent có thể được render nhưng schema chưa có scope tương ứng; summary cần được render theo scope | Chỉ render mỗi field khi scope cho phép; làm rõ consent cho tên người/quote/logo; test từng tổ hợp scope. |
| P1 | `guards.py` — kiểm tra số | Số được kiểm tra theo text node; số có thể bị tách qua HTML markup/entity và lọt | Chuẩn hóa text liền kề trước khi scan; test biến thể markup/Unicode/dấu phân cách. |
| P1 | `guards.py` secret scan | Regex keyword trên output không thay thế secret scanner toàn repo/lịch sử | Dùng scanner chuyên dụng trong CI cho repo/history; giữ guard output làm lớp bổ sung. |
| P2 | `.github/workflows/pages.yml` | Actions theo tag có thể đổi; workflow chưa chạy trên GitHub; điều kiện dùng gitleaks action cần xác nhận | Pin SHA, review quyền/license; chạy PR CI, bật branch protection trước deploy. |
| P2 | `build.py`, `guards.py` — env inputs | Email chưa validate chặt; URL contact owner cấu hình có thể đi tới host ngoài dự kiến | Validate email/CRLF, scheme/host theo provider đã duyệt và kiểm tra redirect query. |

### Bảo vệ CSP hiện có

- `templates/base.html` gửi CSP qua meta: script/style/font/ảnh cùng nguồn, `connect-src 'none'`, `object-src 'none'`, `base-uri 'self'`.
- `guards.py` bắt buộc CSP tồn tại và kiểm tra các directive cốt lõi không bị nới lỏng.
- Quiz không gọi API nên `connect-src 'none'` phù hợp với hiện trạng.
- CSP qua meta không thay thế được mọi HTTP response header; GitHub Pages hiện chưa cấu hình header tùy chỉnh trong workflow này. Chưa QA trên production.

## 6. Setup và chạy local

Yêu cầu Python 3.12.

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Chạy kiểm tra và preview:

```bash
python -m pytest -q
python build.py
python -m http.server -d dist 8000
```

Mở `http://localhost:8000`. Test và build phải pass trước khi mở PR. Sau khi thay đổi CSS/JS/template, kiểm tra visual desktop/mobile và console CSP. Không chỉnh tay `dist/`; build lại từ nguồn.

### Environment variables

| Variable | Mục đích | Khi rỗng |
|---|---|---|
| `HQ_URL` | Nút “Vào HQ” | Nút ẩn; chỉ HTTPS, không query/user/password. |
| `CONTACT_EMAIL` | CTA email | Nút email ẩn. |
| `ZALO_URL` | Link Zalo OA/Page đã duyệt | Nút Zalo ẩn. |
| `MESSENGER_URL` | Link Messenger Page đã duyệt | Nút Messenger ẩn. |
| `SITE_URL` | Canonical, robots, sitemap | Các file đó không được tạo. |

Các URL/email này có thể xuất hiện công khai trong HTML; không đặt secret/private link ở đây. Không commit `.env`.

## 7. Quy trình làm việc cho AI agent/developer

1. Đọc `AGENTS.md`; xem `git status` và diff để giữ nguyên thay đổi có sẵn.
2. Xác định task, file liên quan và tiêu chí hoàn tất; không mở rộng phạm vi tự ý.
3. Sửa đúng nguồn: copy `content/site.json`, case `data/cases.json`, layout `templates/`, giao diện `assets/`.
4. Thêm/điều chỉnh tests cho logic consent, guard, build hoặc quiz khi cần.
5. Chạy pytest, build, preview và xem browser console nếu có thay đổi web.
6. Đọc diff/output như người ngoài; kiểm tra tên khách, số liệu, link, secret và claim.
7. Stage file cụ thể; **không chạy `git add .`**. Không commit `.env`, cache hoặc output build.
8. Mở PR nhỏ, ghi mục tiêu/lý do/files/test/QA/decision còn chờ.
9. Báo cáo điều đã làm, chưa làm và chưa xác nhận; không nói “đã deploy” nếu mới chạy local.

## 8. Lệnh bàn giao Git cho owner

Các thay đổi hiện chưa nằm trên GitHub. Owner cần đưa bản làm việc vào branch riêng trước. Trong checkout GitHub thật:

```bash
git status --short
git switch -c feat/portfolio-hardening
# Copy/cherry-pick các thay đổi đã review vào branch này.
git diff --check
python -m pytest -q
python build.py
git diff
```

Sau đó stage file có chủ đích, commit, push branch và mở Pull Request. Không merge/deploy production trước khi P0/P1 được owner xử lý, CI pass và nội dung public được duyệt.

## 9. Definition of Done

- [ ] Đọc và tuân thủ `AGENTS.md`.
- [ ] Copy, logo, contact và privacy notice được owner duyệt.
- [ ] Mọi case/metric/name/logo đúng scope consent; không có dữ liệu giả.
- [ ] QC P1 được giải quyết hoặc ghi rõ issue/owner/deadline trong PR.
- [ ] `python -m pytest -q` và `python build.py` pass.
- [ ] Browser QA desktop/mobile/quiz/CSP xong nếu có thay đổi giao diện.
- [ ] CI GitHub pass; branch protection và Pages được xác nhận trước production.
- [ ] Diff được đọc lại; chỉ stage file dự định.
- [ ] Báo cáo đã hoàn tất/chưa hoàn tất/chưa xác nhận.

## 10. Prompt có thể giao trực tiếp cho AI coding agent

> Đọc `AGENTS.md`, `README.md` và `TEAM_RUNBOOK.md` trước khi làm. Kiểm tra `git status` và diff hiện tại; không ghi đè thay đổi có sẵn. Thực hiện task được owner giao trong phạm vi repo này, ưu tiên P0/P1 theo runbook. Không bịa case, số liệu, khách hàng, giá, claim, link liên hệ hoặc consent. Không dùng `git add .`. Sau khi sửa, chạy `python -m pytest -q` và `python build.py`; nếu môi trường không chạy được, ghi rõ. Với thay đổi web, preview và kiểm tra desktop/mobile/console. Trả kết quả gồm: mục tiêu, file đã sửa, lý do, kết quả kiểm tra, rủi ro còn lại và quyết định owner cần chốt. Không deploy hoặc merge nếu chưa được owner chỉ định.
