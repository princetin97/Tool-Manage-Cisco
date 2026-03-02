# Cisco Switch Configuration & Backup Tool

Ứng dụng giao diện đồ họa (GUI) giúp quản lý, cấu hình hàng loạt và sao lưu (backup) dữ liệu cho các thiết bị Cisco Switch (đặc biệt tối ưu cho dòng Cisco SF300).

## 🚀 Tính năng chính
*   **Quản lý hàng loạt:** Kết nối và thực thi lệnh cùng lúc trên nhiều thiết bị.
*   **Sao lưu cấu hình (Backup):** Tự động tải `running-config`, làm sạch dữ liệu và lưu trữ với tên file theo Hostname + IP + Ngày tháng.
*   **Linh hoạt:** Cho phép chọn thư mục lưu trữ backup tùy ý (Local hoặc Network Drive).
*   **Tiện lợi:** Hỗ trợ nhập khẩu (Import) danh sách thiết bị nhanh chóng từ file CSV.
*   **Đa luồng (Multithreading):** Thực hiện kết nối và backup đồng thời, không gây treo giao diện.

---

## 🛠 Chuẩn bị môi trường

Để chạy được Tool, máy tính của bạn cần cài đặt **Python** và các thư viện hỗ trợ.

### 1. Cài đặt Python
*   Tải Python phiên bản mới nhất (3.8 trở lên) tại: [python.org](https://www.python.org/downloads/)
*   **Lưu ý:** Khi cài đặt, hãy tích chọn vào ô **"Add Python to PATH"**.

### 2. Cài đặt các thư viện cần thiết
Mở công cụ **Command Prompt (CMD)** hoặc **PowerShell** và chạy lệnh sau để cài đặt các thư viện kết nối:

```bash
pip install netmiko paramiko
```

---

## 📖 Hướng dẫn sử dụng

### 1. Khởi động Tool
Nháy đúp vào file `Manage_Cisco.py` hoặc chạy bằng lệnh trong CMD:
```bash
python Manage_Cisco.py
```

### 2. Nhập thông tin thiết bị
Có 3 cách để thêm thiết bị:
*   **Thủ công:** Nhấn nút `➕ Thêm thiết bị` và nhập IP, Username, Password.
*   **Nhân bản:** Nhấn nút `Nhân bản` ở cuối mỗi dòng để tạo nhanh dòng mới.
*   **Từ file CSV (Khuyên dùng):** 
    *   Nhấn `📤 Xuất khẩu file mẫu CSV` để lấy file mẫu.
    *   Điền thông tin vào file CSV theo đúng định dạng.
    *   Nhấn `📥 Nhập khẩu thiết bị từ CSV` để nạp toàn bộ danh sách vào Tool.

### 3. Kết nối thiết bị
*   Nhấn `🔄 Kết nối đến tất cả thiết bị` để kiểm tra trạng thái Switch.
*   Trạng thái sẽ hiển thị: 🟡 (Đang nối), 🟢 (Thành công), 🔴 (Thất bại).

### 4. Sao lưu cấu hình (Backup)
1.  Tại khung **"Đường dẫn lưu Backup"**, nhấn `📂 Chọn thư mục` để chọn nơi chứa file (ví dụ: ổ D, ổ cứng mạng...).
2.  Sau khi các thiết bị đã hiện đèn 🟢, nhấn nút **"💾 Sao lưu cấu hình (Backup)"**.
3.  Kết quả sẽ hiển thị trong ô **Log (Nhật ký)**.

### 5. Thực thi lệnh cấu hình
1.  Nhập các câu lệnh Cisco CLI vào khung **"Lệnh Cấu Hình"**.
2.  Nhấn nút **"🚀 Thực Thi Lệnh Tới Các Thiết Bị Đã Kết Nối"**.
3.  Tool hỗ trợ các phím đặc biệt như `<ENTER>` hoặc `<Y>` cho các xác nhận trong CLI.

---

## 📂 Cấu trúc file CSV mẫu
File CSV của bạn phải có tiêu đề chính xác như sau:
`ip,username,password`

---

## ⚠️ Lưu ý
*   Đảm bảo máy tính của bạn có thể "Ping" thấy các địa chỉ IP của Switch.
*   Dịch vụ **SSH** phải được bật trên thiết bị Cisco.
*   Mặc định Tool sử dụng `device_type: cisco_s300`. Nếu dùng cho các dòng Switch khác (ví dụ Catalyst), hãy đảm bảo cấu trúc lệnh tương thích.
