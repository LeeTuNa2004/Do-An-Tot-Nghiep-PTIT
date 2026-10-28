import os
import subprocess
import yaml
import streamlit as st

# Tiêu đề trang Web
st.set_page_config(
    page_title="MPLS L3VPN Automation Portal", page_icon="🌐", layout="centered"
)

st.title("🌐 Cổng Tự Động Hóa MPLS L3VPN")
st.write(
    "Điền thông tin khách hàng vào form bên dưới và nhấn nút để đẩy cấu hình tự động xuống thiết bị qua Ansible."
)

# Tạo Form nhập liệu
with st.form("l3vpn_form"):
  st.subheader("1. Chọn Router PE")
  pe_router = st.selectbox(
      "Chọn thiết bị PE đích trong EVE-NG:", ["pe_1", "pe_2", "pe_3", "pe_4"]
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
  # Cho phép chọn giao thức định tuyến PE-CE
  routing_protocol = st.selectbox(
      "Giao thức định tuyến PE-CE:", ["BGP", "OSPF", "Static"]
  )

  col3, col4 = st.columns(2)
  with col3:
    customer_ce_ip = st.text_input("IP của CE Router", value="192.168.10.2")
  with col4:
    customer_asn = 0
    customer_ospf_process = 0
    
    if routing_protocol == "BGP":
      customer_asn = st.number_input(
          "ASN của Khách hàng", min_value=1, max_value=65535, value=65100
      )
    elif routing_protocol == "OSPF":
      customer_ospf_process = st.number_input(
          "OSPF Process ID", min_value=1, max_value=65535, value=10
      )
    else:
      st.info("Khách hàng dùng Static Route, không cần cấu hình ASN hay OSPF Process.")

  # Nút bấm Launch
  submitted = st.form_submit_button("🚀 Launch / Triển khai L3VPN")

  if submitted:
    # Bước 1: Xác định đường dẫn file host_vars tương ứng với PE được chọn
    host_var_file = f"inventory/host_vars/{pe_router}.yaml"

    # Bước 2: Đọc file host_vars hiện tại (nếu có) để kiểm tra trùng lặp
    existing_customers = []
    if os.path.exists(host_var_file):
      with open(host_var_file, "r") as f:
        data = yaml.safe_load(f)
        if data and "l3vpn_customers" in data:
          existing_customers = data["l3vpn_customers"]

    # Bước 3: Kiểm tra xem tên khách hàng / VRF đã tồn tại trên PE này chưa
    is_duplicate = False
    for cust in existing_customers:
      if cust.get("name") == customer_vrf:
        is_duplicate = True
        break

    if is_duplicate:
      st.error(
          f"❌ Lỗi: Tên khách hàng / VRF '{customer_vrf}' đã tồn tại trên thiết bị {pe_router}. Vui lòng nhập tên khác!"
      )
    else:
      # Bước 4: Đóng gói thông tin khách hàng mới
      new_customer = {
          "name": customer_vrf,
          "rd": customer_rd,
          "rt": customer_rt,
          "ce_interface": ce_interface,
          "ce_ip": f"{ce_ip} {ce_mask}",
          "customer_ce_ip": customer_ce_ip,
          "routing_protocol": routing_protocol.lower(),
      }

      # Thêm trường tương ứng tùy theo giao thức định tuyến PE-CE
      if routing_protocol == "BGP":
        new_customer["customer_asn"] = int(customer_asn)
      elif routing_protocol == "OSPF":
        new_customer["customer_ospf_process"] = int(customer_ospf_process)

      existing_customers.append(new_customer)

      # Ghi đè cập nhật lại file host_vars tương ứng
      host_data = {"l3vpn_customers": existing_customers}
      with open(host_var_file, "w") as f:
        yaml.dump(host_data, f, sort_keys=False)

      st.info(
          f"⏳ Đang thực thi Ansible Playbook cấu hình cho {customer_vrf} trên"
          f" {pe_router}..."
      )

      # Bước 5: Gọi lệnh chạy Ansible Playbook (Đã thu gọn thành 1 dòng duy nhất)
      try:
        cmd = f"ansible-playbook -i inventory/hosts.yaml playbooks/deploy_all.yaml --limit rr_routers,{pe_router}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)

        st.success(
            "🎉 Triển khai đồng bộ RR và PE thành công rực rỡ! Kiểm tra log bên dưới:"
        )
        st.code(result.stdout, language="bash")

      except subprocess.CalledProcessError as e:
        st.error("❌ Triển khai thất bại! Vui lòng kiểm tra lại log lỗi:")
        st.code(e.stderr, language="bash")
