# AI Chatbot Flask Application 🤖

Ứng dụng web chatbot hoàn chỉnh sử dụng Flask, MySQL và Google Gemini API với giao diện người dùng hiện đại.

## 🚀 Tính năng

- ✅ **Xác thực người dùng**: Đăng ký, đăng nhập với JWT authentication
- ✅ **Chat AI thông minh**: Sử dụng Google Gemini API
- ✅ **Lưu trữ hội thoại**: Quản lý và xem lại lịch sử chat
- ✅ **Giao diện hiện đại**: Responsive design, giống Messenger
- ✅ **Bảo mật cao**: Mã hóa mật khẩu, JWT tokens
- ✅ **Quản lý hội thoại**: Sửa tiêu đề, xóa hội thoại
- ✅ **Realtime UI**: Loading indicators, typing animations

## 🛠️ Công nghệ sử dụng

- **Backend**: Flask, SQLAlchemy, JWT-Extended
- **Database**: MySQL
- **AI**: Google Gemini API
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Security**: Bcrypt, CORS, Input validation

## 📁 Cấu trúc dự án

```
flask-chatbot/
├── app.py                 # Flask application entry point
├── config.py              # Configuration settings
├── models.py              # Database models
├── gemini_service.py      # Google Gemini AI service
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables example
├── README.md             # This file
├── database/
│   └── schema.sql        # Database schema
├── routes/
│   ├── __init__.py
│   ├── auth.py           # Authentication routes
│   └── chat.py           # Chat routes
├── templates/
│   ├── index.html        # Homepage
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   └── chat.html         # Chat interface
└── static/
    ├── css/
    │   ├── style.css     # Main styles
    │   └── chat.css      # Chat interface styles
    └── js/
        ├── auth.js       # Authentication utilities
        └── chat.js       # Chat functionality
```

## 🔧 Cài đặt và chạy ứng dụng

### 1. Chuẩn bị môi trường

```bash
# Clone hoặc tải về mã nguồn
cd flask-chatbot

# Tạo virtual environment (khuyên dùng)
python -m venv venv

# Kích hoạt virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. Thiết lập cơ sở dữ liệu MySQL

```bash
# Đăng nhập MySQL
mysql -u root -p

# Chạy script tạo database
mysql -u root -p < database/schema.sql

# Hoặc copy-paste nội dung schema.sql vào MySQL Workbench
```

### 4. Cấu hình environment variables

```bash
# Copy file .env.example thành .env
copy .env.example .env

# Chỉnh sửa file .env với thông tin thực tế:
```

Nội dung file `.env`:
```env
SECRET_KEY=your-super-secret-key-change-this-in-production
JWT_SECRET_KEY=jwt-secret-string-change-this-in-production

DB_USERNAME=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=chatbot_db

GEMINI_API_KEY=your-gemini-api-key-here
```

### 5. Lấy Google Gemini API Key

1. Truy cập [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Đăng nhập bằng tài khoản Google
3. Tạo API key mới
4. Copy API key và dán vào file `.env`

### 6. Chạy ứng dụng

```bash
python app.py
```

Ứng dụng sẽ chạy tại: **http://localhost:5000**

## 🎯 Hướng dẫn sử dụng

### 1. Truy cập ứng dụng
- Mở trình duyệt và truy cập `http://localhost:5000`

### 2. Đăng ký tài khoản
- Click "Đăng ký ngay" 
- Nhập thông tin: tên đăng nhập (≥3 ký tự), email, mật khẩu (≥6 ký tự)
- Click "Đăng ký"

### 3. Đăng nhập
- Nhập tên đăng nhập/email và mật khẩu
- Click "Đăng nhập"

### 4. Sử dụng chatbot
- Click "Hội thoại mới" để bắt đầu chat
- Nhập câu hỏi và nhấn Enter hoặc click 📤
- AI sẽ trả lời dựa trên Google Gemini
- Xem lịch sử hội thoại trong sidebar bên trái

### 5. Quản lý hội thoại
- **Sửa tiêu đề**: Click ✏️ ở header chat
- **Xóa hội thoại**: Click 🗑️ ở header chat
- **Xem lịch sử**: Click vào hội thoại trong sidebar

## 🔒 Bảo mật

### JWT Authentication
- Access token không có thời hạn (có thể thay đổi trong `config.py`)
- Token được lưu trong localStorage
- Tự động redirect về login khi token hết hạn

### Password Security
- Mật khẩu được hash bằng Werkzeug security
- Validation: tối thiểu 6 ký tự
- Không lưu plaintext password

### Input Validation
- Validate email format
- Sanitize user input để tránh XSS
- Check quyền truy cập hội thoại (user chỉ xem được chat của mình)

### Database Security
- Sử dụng SQLAlchemy ORM để tránh SQL injection
- Foreign key constraints
- Index được tối ưu cho performance

## 🎨 Giao diện

### Responsive Design
- Hỗ trợ desktop, tablet và mobile
- Sidebar có thể ẩn/hiện trên mobile
- Touch-friendly buttons và inputs

### UI/UX Features
- Loading indicators khi gọi API
- Typing animation khi AI đang trả lời
- Auto-resize textarea
- Smooth scrolling
- Toast notifications
- Modal dialogs

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/register` - Đăng ký
- `POST /api/auth/login` - Đăng nhập
- `GET /api/auth/me` - Lấy thông tin user
- `POST /api/auth/change-password` - Đổi mật khẩu

### Chat
- `GET /api/chat/conversations` - Lấy danh sách hội thoại
- `GET /api/chat/conversations/<id>` - Lấy chi tiết hội thoại
- `POST /api/chat/conversations` - Tạo hội thoại mới
- `POST /api/chat/conversations/<id>/messages` - Gửi tin nhắn
- `PUT /api/chat/conversations/<id>/title` - Sửa tiêu đề
- `DELETE /api/chat/conversations/<id>` - Xóa hội thoại

## 🚨 Troubleshooting

### Lỗi kết nối database
```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server...")
```
**Giải pháp**: 
- Kiểm tra MySQL server đã chạy
- Xác nhận thông tin DB_HOST, DB_PORT trong .env
- Test kết nối MySQL bằng command line

### Lỗi Gemini API
```
google.api_core.exceptions.Unauthenticated: 401 Request is missing required authentication credential
```
**Giải pháp**:
- Kiểm tra GEMINI_API_KEY trong .env
- Đảm bảo API key còn hiệu lực
- Kiểm tra quota API

### Lỗi import module
```
ModuleNotFoundError: No module named 'flask'
```
**Giải pháp**:
```bash
pip install -r requirements.txt
```

### Port 5000 đã được sử dụng
**Giải pháp**: Thay đổi port trong `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

## 🔄 Development Mode

### Debug Mode
- Tự động reload khi thay đổi code
- Hiển thị chi tiết lỗi
- Hot reloading cho templates

### Database Migration
```bash
# Nếu cần thay đổi schema
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

## 📊 Performance Tips

### Database Optimization
- Đã tạo index cho các trường thường query (user_id, created_at)
- Sử dụng foreign key constraints
- Pagination cho danh sách hội thoại (có thể mở rộng)

### Frontend Optimization
- Minify CSS/JS cho production
- Sử dụng CDN cho fonts
- Lazy loading cho hội thoại cũ

## 🤝 Đóng góp

1. Fork project
2. Tạo feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.

## 👨‍💻 Tác giả

Được phát triển với ❤️ sử dụng Flask và Google Gemini AI

---

**Lưu ý**: Đây là ứng dụng demo/học tập. Để deploy production, cần:
- Sử dụng production database server
- Thiết lập HTTPS
- Cấu hình environment variables an toàn
- Sử dụng production WSGI server (Gunicorn, uWSGI)
- Setup monitoring và logging
- Implement rate limiting
