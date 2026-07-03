# 📋 HỆ THỐNG ĐIỂM DANH HỌP – QR CODE

## Giới thiệu
Hệ thống điểm danh thông minh bằng mã QR cho cuộc họp.
Khi vào họp, quét QR → biết ngay thành phần và số lượng tham dự.

---

## Cài đặt và chạy

### Windows (Đơn giản nhất)
1. Cài Python tại https://python.org (tích chọn "Add to PATH")
2. Giải nén thư mục này
3. **Nhấp đúp vào file `chay.bat`**
4. Mở trình duyệt vào `http://localhost:5000`

### Thủ công
```bash
pip install -r requirements.txt
python app.py
```

---

## Hướng dẫn sử dụng

### Bước 1: Thêm thành viên
- Vào **👥 Thành viên** → Điền thông tin → Nhấn **Thêm**
- Hệ thống tự động tạo mã QR cho từng người
- Nhấp vào ảnh QR → Chuột phải → Lưu → In ra hoặc gửi Zalo

### Bước 2: Tạo cuộc họp
- Vào **🏠 Trang chủ** → Điền tên họp, thời gian, địa điểm
- Nhấn **Tạo & Mở điểm danh** → Chuyển sang màn hình Dashboard

### Bước 3: Chiếu Dashboard
- Màn hình Dashboard hiển thị real-time (cập nhật mỗi 3 giây)
- Kết nối máy tính với TV/máy chiếu để mọi người nhìn thấy

### Bước 4: Điểm danh
- Người tham dự **quét mã QR** bằng điện thoại
- Bấm **"Xác nhận tôi có mặt"**
- Dashboard tự cập nhật ngay lập tức

---

## Lưu ý quan trọng
- Điện thoại và máy tính phải **cùng mạng WiFi**
- Nếu đổi mạng WiFi, vào **👥 Thành viên** → **Tạo lại tất cả mã QR**
- Dữ liệu lưu trong file `diemdanh.db` (SQLite)

---

## Cấu trúc thư mục
```
diemdanh-hop/
├── app.py              Ứng dụng chính
├── models.py           Cơ sở dữ liệu
├── requirements.txt    Danh sách thư viện
├── chay.bat            Script chạy (Windows)
├── static/qr/          Ảnh mã QR (tự tạo)
└── templates/          Giao diện HTML
```

---

Phát triển bởi: Hệ thống Điểm Danh QR | 2024
