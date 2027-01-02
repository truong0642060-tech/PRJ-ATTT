# Đề tài 04 – Đường cơ sở an toàn cho danh tính số (Thành viên 1)

## Yêu cầu
- Docker Desktop (đang chạy)
- Node.js >= 18

## Hướng dẫn khởi chạy
1. Tạo file môi trường: `cp .env.example .env` (điền mật khẩu thật vào `.env`).
2. Chạy Keycloak: `docker compose up -d` (truy cập `http://localhost:8080`).
3. Import cấu hình baseline (nếu dựng mới): Tạo Realm từ `configs/realm-export-baseline-sanitized.json` và cập nhật lại `KC_CLIENT_SECRET` vào `.env`.
4. Chạy Web App:
   ```bash
   cd app
   npm install
   npm start