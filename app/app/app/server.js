require('dotenv').config({ path: '../.env' });
const express = require('express');
const session = require('express-session');
const Keycloak = require('keycloak-connect');

const app = express();
const PORT = process.env.APP_PORT || 3000;

const memoryStore = new session.MemoryStore();
app.use(session({
  secret: process.env.SESSION_SECRET || 'dev_secret_key',
  resave: false,
  saveUninitialized: true,
  store: memoryStore
}));

const kcConfig = {
  realm: process.env.KC_REALM || 'education-realm',
  'auth-server-url': process.env.KC_URL || 'http://localhost:8080',
  'ssl-required': 'none',
  resource: process.env.KC_CLIENT_ID || 'web-app-client',
  credentials: {
    secret: process.env.KC_CLIENT_SECRET || 'REPLACE_WITH_SECRET'
  },
  'confidential-port': 0
};

const keycloak = new Keycloak({ store: memoryStore }, kcConfig);
app.use(keycloak.middleware());

app.get('/', (req, res) => {
  res.send(`
    <h2>Hệ thống Học tập - Baseline IAM</h2>
    <ul>
      <li><a href="/student">Khu vực Sinh viên (Student, Teacher, Admin)</a></li>
      <li><a href="/teacher">Khu vực Giảng viên (Teacher, Admin)</a></li>
      <li><a href="/admin">Khu vực Quản trị (Chỉ Admin)</a></li>
      <li><a href="/logout">Đăng xuất</a></li>
    </ul>
  `);
});

app.get('/student', keycloak.protect(['Student', 'Teacher', 'Admin']), (req, res) => {
  const user = req.kauth.grant.access_token.content.preferred_username;
  res.send(`<h3>Xin chào ${user}!</h3><p>Bạn có quyền truy cập khu vực Sinh viên.</p><a href="/">Quay lại</a>`);
});

app.get('/teacher', keycloak.protect(['Teacher', 'Admin']), (req, res) => {
  const user = req.kauth.grant.access_token.content.preferred_username;
  res.send(`<h3>Xin chào ${user}!</h3><p>Bạn có quyền truy cập khu vực Giảng viên (Chấm điểm / Quản lý lớp).</p><a href="/">Quay lại</a>`);
});

app.get('/admin', keycloak.protect('Admin'), (req, res) => {
  const user = req.kauth.grant.access_token.content.preferred_username;
  res.send(`<h3>Xin chào ${user}!</h3><p>Bạn có quyền truy cập khu vực Quản trị hệ thống.</p><a href="/">Quay lại</a>`);
});

app.listen(PORT, () => {
  console.log(`App đang chạy tại http://localhost:${PORT}`);
});