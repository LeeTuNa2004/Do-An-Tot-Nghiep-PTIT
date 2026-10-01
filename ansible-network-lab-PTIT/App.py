import streamlit as str_lit  # Đổi tên biến tạm cho gọn hoặc dùng trực tiếp streamlit

# Tiêu đề trang Web
str_lit.set_page_config(
    page_title="MPLS L3VPN Automation Portal", page_icon="🌐", layout="centered"
)

str_lit.title("🌐 Cổng Tự Động Hóa MPLS L3VPN (Bản xem trước giao diện)")
str_lit.write(
    "Đây là giao diện thử nghiệm trên máy thật. Bạn có thể điền form và bấm nút"
    " Launch thoải mái!"
)

# Tạo Form nhập liệu
with str_lit.form("l3vpn_form"):
  str_lit.subheader("1. Chọn Router PE")
  pe_router = str_lit.selectbox(
      "Chọn thiết bị PE đích trong EVE-NG:", ["pe1", "pe2"]
  )

  str_lit.subheader("2. Thông tin VRF & Khách hàng")
  col1, col2 = str_lit.columns(2)
  with col1:
    customer_vrf = str_lit.text_input("Tên VRF / Khách hàng", value="KH_ABC")
    customer_rd = str_lit.text_input("Route Distinguisher (RD)", value="65000:100")
    customer_rt = str_lit.text_input("Route Target (RT)", value="65000:100")
  with col2:
    ce_interface = str_lit.text_input("Interface kết nối CE", value="Ethernet0/1")
    ce_ip = str_lit.text_input(
        "IP Interface PE (nhìn xuống CE)", value="192.168.10.1"
    )
    ce_mask = str_lit.text_input("Subnet Mask", value="255.255.255.0")

  str_lit.subheader("3. Thông tin định tuyến phía CE")
  col3, col4 = str_lit.columns(2)
  with col3:
    customer_ce_ip = str_lit.text_input("IP của CE Router", value="192.168.10.2")
  with col4:
    customer_asn = str_lit.number_input(
        "ASN của Khách hàng", min_value=1, max_value=65535, value=65100
    )

  # Nút bấm Launch
  submitted = str_lit.form_submit_button("🚀 Launch / Triển khai L3VPN")

  if submitted:
    # Ở bản xem trước này, ta chỉ in ra màn hình dữ liệu bạn vừa điền
    # chứ không gọi lệnh Ansible nào cả để máy thật không bị lỗi!
    str_lit.success(
        "🎉 [GIẢ LẬP] Đã nhận dữ liệu thành công từ giao diện! Thông tin bạn"
        " vừa điền:"
    )

    # Hiển thị dạng bảng/JSON thông tin bạn vừa nhập cho trực quan
    preview_data = {
        "Router PE": pe_router,
        "VRF Name": customer_vrf,
        "RD": customer_rd,
        "RT": customer_rt,
        "Interface": ce_interface,
        "IP PE": ce_ip,
        "IP CE": customer_ce_ip,
        "ASN": customer_asn,
    }
    str_lit.json(preview_data)
