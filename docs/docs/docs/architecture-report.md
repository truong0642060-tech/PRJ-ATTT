# BÁO CÁO KIẾN TRÚC & ĐƯỜNG CƠ SỞ AN TOÀN (PHẦN THÀNH VIÊN 1)

## 1. Kiến trúc hệ thống
Hệ thống áp dụng mô hình định danh tập trung (Centralized IAM) theo chuẩn **OpenID Connect (OIDC)** trên nền **OAuth 2.0**, gồm 3 thành phần:
1. **User Agent (Trình duyệt):** Người dùng cuối truy cập ứng dụng tại `http://localhost:3000`.
2. **Relying Party (Web App – Node.js/Express):** Bảo vệ các endpoint `/student`, `/teacher`, `/admin` bằng thư viện `keycloak-connect`. Ứng dụng không lưu trữ mật khẩu mà kiểm tra `realm_access.roles` trong Access Token (JWT).
3. **Identity Provider (Keycloak trong Docker):** Chạy tại `http://localhost:8080`, quản lý danh tính (`sv01`, `gv01`, `ad01`), 3 vai trò (`Student`, `Teacher`, `Admin`), cấp token và lưu User Events.

## 2. Luồng xác thực (Authorization Code Flow)
1. Người dùng truy cập endpoint được bảo vệ (ví dụ `/admin`).
2. Ứng dụng chưa có phiên hợp lệ nên chuyển hướng (HTTP 302) sang trang đăng nhập Keycloak.
3. Người dùng xác thực tại Keycloak.
4. Keycloak cấp `Authorization Code` và chuyển hướng về ứng dụng.
5. Ứng dụng dùng `Authorization Code` + `Client Secret` (từ `.env`) đổi lấy `Access Token` và `ID Token`.
6. Ứng dụng đối chiếu vai trò trong token: hợp lệ trả về `200 OK`, vượt quyền trả về `403 Forbidden`.

## 3. Cấu hình Baseline (Bảo mật tối thiểu)
- **Password Policy:** Chưa bật ràng buộc độ phức tạp (cho phép mật khẩu yếu `123456`).
- **Brute Force Detection:** Tắt (`Disabled`).
- **MFA/OTP:** Chưa bắt buộc.
- **Session / Token Lifespan:** Mặc định của Keycloak.
- **Quản lý bí mật:** Đã tách mật khẩu/secret sang `.env` (không bàn giao file `.env` thật). File cấu hình xuất ra (`configs/realm-export-baseline-sanitized.json`) đã thay thế mọi secret thật bằng `"REDACTED_SECRET"`.

## 4. Tổng hợp kết quả kiểm thử (TC01 – TC05)
| Mã TC | Kịch bản | Thao tác | Kết quả mong đợi | Trạng thái |
| :--- | :--- | :--- | :--- | :---: |
| TC01 | Mật khẩu yếu | Đặt mật khẩu `123456` cho `sv01` | Hệ thống chấp nhận lưu | Đạt |
| TC02 | Đăng nhập đúng | Đăng nhập `sv01` / `123456` vào `/student` | Vào trang (200 OK), ghi log `LOGIN` | Đạt |
| TC03 | Đăng nhập sai | Nhập `sv01` / `sai_pass` 3 lần | Từ chối, ghi log `LOGIN_ERROR` | Đạt |
| TC04 | Student truy cập Admin | Dùng `sv01` truy cập `/admin` | Bị chặn (403 Forbidden) | Đạt |
| TC05 | Teacher truy cập ngoài quyền | Dùng `gv01` truy cập `/admin` | Bị chặn (403 Forbidden) | Đạt |