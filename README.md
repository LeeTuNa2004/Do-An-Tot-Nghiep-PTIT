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
do-an-tot-nghiep/
|
├── ansible-network-lab-PTIT/
│   ├── ansible.cfg
│   ├── inventory/
│   │   ├── group_vars/                 # Biến cấu hình chung cho các thiết bị
│   │   │   └── all.yaml
│   │   ├── host_vars/                  # Biến cấu hình riêng cho từng thiết bị
│   │   │   └── pe_1.yaml
│   │   └── hosts.yaml                  # Khai báo danh sách thiết bị mạng
|   |
│   ├── playbooks/                      # Chứa các file Playbook
│   │
│   ├── rulebooks/                      # Chứa các file Rulebook thêm mới cho Event-Driven Ansible
│   │  
│   └── templates/                      # Chứa các file Jinja2 Template
│      
├── web-portal/
│   ├── backend/                        # Sử dụng Ansible làm Backend để gọi đến các Playbook
│   │   ├── ansible_run.py
│   │   ├── conflicts.py
│   │   └── host_vars_io.py
│   └── frontend/                       # Sử dụng Streamlit làm Frontend để tạo biểu mẫu điền thông tin
│       ├── api_client.py
│       ├── app.py
│       └── validators.py
├── Topology.png                        # Sơ đồ thiết kế mạng tổng thể của đồ án
└── README.md                           # Tài liệu hướng dẫn sử dụng dự án
