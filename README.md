# ĐỒ ÁN TỐT NGHIỆP: Ứng dụng Zabbix và Ansible để tự động hóa cấu hình triển khai dịch vụ L3VPN trong miền MPLS


Lưu trữ và cập nhật tiến độ đồ án
![Sơ đồ Topology hệ thống](./Topology.png)

<p align="center">
  <b>Học viện Công nghệ Bưu chính Viễn thông (PTIT)</b><br>
  Khoa Viễn thông 1
</p>

---

## 📌 1. Giới thiệu tổng quan
* **Tên đề tài:** Ứng dụng Zabbix và Ansible để tự động hóa cấu hình triển khai dịch vụ L3VPN trong miền MPLS

---

## ⚙️️ 2. Công nghệ và Công cụ sử dụng
Dự án được phát triển và triển khai dựa trên các công nghệ sau:
* **Hệ điều hành / Môi trường:** Linux (Ubuntu Desktop).
* **Tự động hóa & Triển khai:** Ansible.
* **Mô phỏng mạng:** EVE-NG.
* **Giám sát mạng:** Zabbix.
* **Ngôn ngữ lập trình:** Python.
* **Quản lý mã nguồn:** Git & GitHub.

---

## 📂 3. Cấu trúc thư mục dự án
Kho lưu trữ được tổ chức theo cấu trúc phân cấp rõ ràng như sau:

```text
Do-An-Tot-Nghiep-PTIT/
│
├── ansible-network-lab-PTIT/       # Chứa các kịch bản tự động hóa và file cấu hình Ansible
│   ├── host_vars/                  # Biến cấu hình riêng cho từng thiết bị
│   ├── inventory/                  # Khai báo danh sách thiết bị mạng
│   ├── playbook/                   # Các file playbook triển khai (L3VPN, v.v.)
│   └── App.py / webGUI.py          # Mã nguồn giao diện hoặc script điều khiển
│
├── configs/                        # Chứa các file cấu hình thô (startup-config) của thiết bị
│   ├── CE-1.txt                    # Cấu hình Customer Edge
│   ├── P-1.txt                     # Cấu hình Provider Router
│   └── ...
│
├── Topology.png                    # Sơ đồ thiết kế mạng tổng thể của đồ án
└── README.md                       # Tài liệu hướng dẫn sử dụng dự án
