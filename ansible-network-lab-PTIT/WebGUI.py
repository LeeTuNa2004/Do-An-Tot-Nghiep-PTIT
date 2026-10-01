import subprocess
import yaml
import streamlit as st

# Tiêu đề trang Web
st.set_page_config(
    page_title="MPLS L3VPN Automation Portal", page_icon="🌐", layout="centered"
)

st.title("🌐 Cổng Tự Động Hóa MPLS L3VPN")
st.write(
    "Điền thông tin khách hàng vào form bên dưới và nhấn nút để đẩy cấu hình"
    " tự động xuống thiết bị qua Ansible."
)

# Tạo Form nhập liệu
with st.form("l3vpn_form"):
  st.subheader("1. Chọn Router PE")
  pe_router = st.selectbox(
      "Chọn thiết bị PE đích trong EVE-NG:", ["pe1", "pe2"]
  )

  st.subheader("2. Thông tin VRF & Khách hàng")
  col1, col2 = st.columns(2)
  with col1:
    customer_vrf = st.text_input("Tên VRF / Khách hàng", value="KH_ABC")
    customer_rd = st.text_input("Route Distinguisher (RD)", value="65000:100")
    customer_rt = st.text_input("Route Target (RT)", value="65000:100")
  with col2:
    ce_interface = st.text_input("Interface kết nối CE", value="Ethernet0/1")
    ce_ip = st.text_input("IP Interface PE (nhìn xuống CE)", value="192.168.10.1")
    ce_mask = st.text_input("Subnet Mask", value="255.255.255.0")

  st.subheader("3. Thông tin định tuyến phía CE")
  col3, col4 = st.columns(2)
  with col3:
    customer_ce_ip = st.text_input("IP của CE Router", value="192.168.10.2")
  with col4:
    customer_asn = st.number_input(
        "ASN của Khách hàng", min_value=1, max_value=65535, value=65100
    )

  # Nút bấm Launch
  submitted = st.form_submit_button("🚀 Launch / Triển khai L3VPN")

  if submitted:
    # Bước 1: Đóng gói dữ liệu từ Form thành file YAML động cho Ansible
    var_data = {
        "target_pe": pe_router,
        "customer_vrf": customer_vrf,
        "customer_rd": customer_rd,
        "customer_rt_import": customer_rt,
        "customer_rt_export": customer_rt,
        "ce_interface": ce_interface,
        "ce_ip_address": ce_ip,
        "customer_subnet_mask": ce_mask,
        "customer_ce_ip": customer_ce_ip,
        "customer_asn": int(customer_asn),
    }

    # Ghi đè file biến tạm thời
    with open("dynamic_vars.yaml", "w") as f:
      yaml.dump(var_data, f)

    st.info(
        f"⏳ Đang thực thi Ansible Playbook cấu hình cho {customer_vrf} trên"
        f" {pe_router}..."
    )

    # Bước 2: Gọi lệnh chạy ansible-playbook ngầm bằng Python
    try:
      cmd = [
          "ansible-playbook",
          "-i",
          "inventory.yaml",
          "deploy_l3vpn.yaml",
          "-e",
          "@dynamic_vars.yaml",
      ]
      result = subprocess.run(cmd, capture_output=True, text=True, check=True)

      # Bước 3: Hiển thị kết quả trả về từ Ansible
      st.success(
          "🎉 Triển khai dịch vụ L3VPN thành công rực rỡ! Kiểm tra log bên"
          " dưới:"
      )
      st.code(result.stdout, language="bash")

    except subprocess.CalledProcessError as e:
      st.error("❌ Triển khai thất bại! Vui lòng kiểm tra lại log lỗi:")
      st.code(e.stderr, language="bash")
