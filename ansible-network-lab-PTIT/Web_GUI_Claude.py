"""
Cổng tự động hóa MPLS L3VPN (Streamlit + Ansible).

Người dùng nhập thông tin khách hàng trên web -> chương trình kiểm tra dữ liệu
-> ghi vào file host_vars của PE -> chạy Ansible để đẩy cấu hình xuống thiết bị.

Cách chạy (từ thư mục dự án, nơi có inventory/ và playbooks/):
    streamlit run WebGUI.py

Bố cục file (đọc từ trên xuống):
    1. Cấu hình chung     : đường dẫn, danh sách PE, giao thức
    2. Kiểm tra dữ liệu   : validate_and_build, find_conflicts
    3. Đọc/ghi host_vars  : save_host_vars, restore_host_vars
    4. Chạy Ansible       : run_playbook
    5. Triển khai         : deploy_customer (ghép các bước trên, có khóa + hoàn tác)
    6. Giao diện          : main()
"""

import ipaddress
import os
import re
import subprocess
import threading
from pathlib import Path

import streamlit as st
import yaml

# =============================================================================
# 1. CẤU HÌNH CHUNG
# =============================================================================
# Đặt WebGUI.py cùng thư mục với inventory/ và playbooks/.
# Nếu để ở chỗ khác, hãy sửa BASE_DIR cho đúng.
BASE_DIR = Path(__file__).resolve().parent
HOST_VARS_DIR = BASE_DIR / "inventory" / "host_vars"
INVENTORY_FILE = BASE_DIR / "inventory" / "hosts.yaml"
PLAYBOOK_FILE = BASE_DIR / "playbooks" / "deploy_all.yaml"

PE_ROUTERS = ["pe_1", "pe_2", "pe_3", "pe_4"]
ROUTING_PROTOCOLS = ["BGP", "OSPF", "Static"]
ANSIBLE_TIMEOUT = 600  # giây; quá thời gian này thì dừng Ansible

# Các mẫu (regex) để kiểm tra dữ liệu nhập
VRF_NAME_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,32}")
RD_RT_PATTERN = re.compile(r"\d+:\d+")  # ví dụ 65000:100
# Tên interface, ví dụ Ethernet0/1 hoặc GigabitEthernet0/0/1.100
INTERFACE_PATTERN = re.compile(r"[A-Za-z][A-Za-z-]*\d+(/\d+)*(\.\d+)?")


# =============================================================================
# 2. KIỂM TRA DỮ LIỆU NHẬP
# =============================================================================
def validate_and_build(form):
    """Kiểm tra dữ liệu người dùng nhập và tạo dict khách hàng mới.

    Trả về (customer, errors):
      - customer: dict đúng định dạng để ghi vào host_vars (None nếu có lỗi)
      - errors:   danh sách câu báo lỗi (rỗng nếu mọi thứ hợp lệ)
    """
    errors = []

    if not VRF_NAME_PATTERN.fullmatch(form["vrf"]):
        errors.append("Tên VRF chỉ gồm chữ, số, '_' hoặc '-', tối đa 32 ký tự.")
    if not RD_RT_PATTERN.fullmatch(form["rd"]):
        errors.append("RD phải có dạng số:số, ví dụ 65000:100.")
    if not RD_RT_PATTERN.fullmatch(form["rt"]):
        errors.append("RT phải có dạng số:số, ví dụ 65000:100.")
    if not INTERFACE_PATTERN.fullmatch(form["interface"]):
        errors.append("Tên interface không hợp lệ, ví dụ Ethernet0/1.")

    # Module ipaddress tự kiểm tra IP và mask có hợp lệ hay không
    pe_if = None
    try:
        pe_if = ipaddress.ip_interface(f"{form['pe_ip']}/{form['mask']}")
    except ValueError:
        errors.append("IP phía PE hoặc Subnet Mask không hợp lệ.")

    ce_addr = None
    try:
        ce_addr = ipaddress.ip_address(form["ce_ip"])
    except ValueError:
        errors.append("IP của CE Router không hợp lệ.")

    if pe_if is not None and ce_addr is not None:
        if ce_addr not in pe_if.network:
            errors.append("IP của CE phải cùng subnet với IP phía PE.")
        elif ce_addr == pe_if.ip:
            errors.append("IP của CE không được trùng với IP phía PE.")

    if errors:
        return None, errors

    # Giữ nguyên tên các khóa như bản cũ để không ảnh hưởng template Ansible
    customer = {
        "name": form["vrf"],
        "rd": form["rd"],
        "rt": form["rt"],
        "ce_interface": form["interface"],
        "ce_ip": f"{pe_if.ip} {pe_if.netmask}",  # dạng "IP mask"
        "customer_ce_ip": str(ce_addr),
        "routing_protocol": form["protocol"].lower(),
    }
    # Thêm trường tương ứng tùy theo giao thức định tuyến PE-CE
    if form["protocol"] == "BGP":
        customer["customer_asn"] = form["asn"]
    elif form["protocol"] == "OSPF":
        customer["customer_ospf_process"] = form["ospf_process"]

    return customer, []


def find_conflicts(new_customer, existing_customers):
    """So khách hàng mới với các khách hàng đã có trên cùng một PE.

    Trả về danh sách mô tả điểm trùng (rỗng nếu không trùng).
    Lưu ý: các VRF khác nhau ĐƯỢC PHÉP dùng chung dải IP nên không so subnet.
    """
    conflicts = []
    for old in existing_customers:
        old_name = old.get("name")
        if old_name == new_customer["name"]:
            conflicts.append(f"tên VRF '{old_name}' đã tồn tại")
        old_interface = str(old.get("ce_interface", ""))
        if old_interface.lower() == new_customer["ce_interface"].lower():
            conflicts.append(
                f"interface {old_interface} đang được khách hàng '{old_name}' sử dụng"
            )
        if old.get("rd") == new_customer["rd"]:
            conflicts.append(
                f"RD {old.get('rd')} đang được khách hàng '{old_name}' sử dụng"
            )
    return conflicts


# =============================================================================
# 3. ĐỌC / GHI FILE host_vars
# =============================================================================
def host_vars_path(pe_router):
    """Đường dẫn file host_vars của một PE, ví dụ inventory/host_vars/pe_1.yaml."""
    return HOST_VARS_DIR / f"{pe_router}.yaml"


def save_host_vars(path, data):
    """Ghi dict ra file YAML.

    Ghi vào file tạm trước rồi mới đổi tên (os.replace), nhờ vậy nếu chương trình
    bị ngắt giữa chừng thì file chính vẫn còn nguyên, không bị hỏng một nửa.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    with open(temp_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)
    os.replace(temp_path, path)


def restore_host_vars(path, original_text):
    """Đưa file host_vars về như trước khi sửa.

    original_text là nội dung gốc; None nghĩa là file trước đó chưa tồn tại.
    """
    if original_text is None:
        path.unlink(missing_ok=True)
    else:
        path.write_text(original_text, encoding="utf-8")


# =============================================================================
# 4. CHẠY ANSIBLE
# =============================================================================
def to_text(value):
    """Đổi bytes / None thành chuỗi (TimeoutExpired có thể trả về bytes)."""
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def join_logs(stdout, stderr):
    """Gộp stdout và stderr thành một log. Ansible thường in lỗi task ra stdout."""
    parts = []
    out, err = to_text(stdout), to_text(stderr)
    if out:
        parts.append("=== STDOUT ===\n" + out)
    if err:
        parts.append("=== STDERR ===\n" + err)
    return "\n\n".join(parts)


def run_playbook(pe_router):
    """Chạy Ansible, giới hạn ở nhóm rr_routers và PE được chọn.

    Trả về (thành_công, thông_báo, log).
    """
    # Dùng danh sách tham số, KHÔNG dùng shell=True, để không bị chèn lệnh
    command = [
        "ansible-playbook",
        "-i", str(INVENTORY_FILE),
        str(PLAYBOOK_FILE),
        "--limit", f"rr_routers,{pe_router}",
    ]
    try:
        result = subprocess.run(
            command,
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            check=True,  # lệnh trả về mã lỗi -> ném CalledProcessError
            timeout=ANSIBLE_TIMEOUT,
        )
        message = "🎉 Triển khai đồng bộ RR và PE thành công! Kiểm tra log bên dưới:"
        return True, message, result.stdout
    except subprocess.CalledProcessError as e:
        message = "❌ Triển khai thất bại. Xem log lỗi bên dưới:"
        return False, message, join_logs(e.stdout, e.stderr)
    except subprocess.TimeoutExpired as e:
        return (
            False,
            f"❌ Ansible chạy quá {ANSIBLE_TIMEOUT} giây nên đã bị dừng. "
            "Cấu hình trên thiết bị có thể đang dở dang, hãy kiểm tra lại thiết bị.",
            join_logs(e.stdout, e.stderr),
        )
    except FileNotFoundError:
        return (
            False,
            "❌ Không tìm thấy lệnh 'ansible-playbook'. "
            "Hãy kiểm tra Ansible đã được cài và nằm trong PATH.",
            "",
        )


# =============================================================================
# 5. TRIỂN KHAI: GHÉP CÁC BƯỚC LẠI
# =============================================================================
@st.cache_resource(show_spinner=False)
def get_deploy_lock():
    """Tạo MỘT khóa dùng chung cho mọi người đang mở trang.

    @st.cache_resource giữ lại cùng một đối tượng cho mọi phiên, nên khi hai người
    bấm Launch cùng lúc, người thứ hai phải chờ người thứ nhất xong.
    """
    return threading.Lock()


def deploy_customer(pe_router, customer):
    """Thêm khách hàng vào host_vars của PE rồi chạy Ansible.

    Trả về (thành_công, thông_báo, log).
    Nếu Ansible lỗi, file host_vars được khôi phục như cũ để có thể thử lại.
    """
    path = host_vars_path(pe_router)

    # Mỗi lúc chỉ một người được đọc-sửa-ghi file và chạy Ansible
    with get_deploy_lock():
        # Bước 1: đọc file hiện có, nhớ nội dung gốc để hoàn tác khi cần
        existed = path.exists()
        original_text = path.read_text(encoding="utf-8") if existed else ""
        try:
            data = yaml.safe_load(original_text) or {}
        except yaml.YAMLError:
            message = f"❌ File {path.name} bị lỗi cú pháp YAML, hãy sửa tay trước."
            return False, message, ""
        if not isinstance(data, dict):
            return False, f"❌ File {path.name} phải có dạng 'khóa: giá trị'.", ""

        # Bước 2: kiểm tra trùng lặp trên PE này
        customers = data.get("l3vpn_customers") or []
        conflicts = find_conflicts(customer, customers)
        if conflicts:
            detail = "; ".join(conflicts)
            message = f"❌ Trùng cấu hình trên {pe_router}: {detail}. Vui lòng đổi lại!"
            return False, message, ""

        # Bước 3: thêm khách hàng mới, giữ nguyên mọi biến khác trong file
        customers.append(customer)
        data["l3vpn_customers"] = customers
        save_host_vars(path, data)

        # Bước 4: chạy Ansible; nếu lỗi thì khôi phục file như cũ
        ok, message, log = run_playbook(pe_router)
        if not ok:
            restore_host_vars(path, original_text if existed else None)
            message += " File host_vars đã được khôi phục như cũ, bạn có thể thử lại."
        return ok, message, log


# =============================================================================
# 6. GIAO DIỆN WEB
# =============================================================================
def main():
    st.set_page_config(
        page_title="MPLS L3VPN Automation Portal", page_icon="🌐", layout="centered"
    )
    st.title("🌐 Cổng Tự Động Hóa MPLS L3VPN")
    st.write(
        "Điền thông tin khách hàng vào form bên dưới và nhấn nút để đẩy cấu hình "
        "tự động xuống thiết bị qua Ansible."
    )

    st.subheader("1. Chọn Router PE")
    pe_router = st.selectbox("Chọn thiết bị PE đích trong EVE-NG:", PE_ROUTERS)

    st.subheader("2. Thông tin VRF & Khách hàng")
    col1, col2 = st.columns(2)
    with col1:
        customer_vrf = st.text_input("Tên VRF / Khách hàng", value="KH_ABC")
        customer_rd = st.text_input("Route Distinguisher (RD)", value="65000:100")
        customer_rt = st.text_input("Route Target (RT)", value="65000:100")
    with col2:
        ce_interface = st.text_input("Interface kết nối CE", value="Ethernet0/1")
        pe_ip = st.text_input("IP Interface PE (nhìn xuống CE)", value="192.168.10.1")
        ce_mask = st.text_input("Subnet Mask", value="255.255.255.0")

    st.subheader("3. Thông tin định tuyến phía CE")
    # Không dùng st.form: trong form, đổi giao thức sẽ KHÔNG làm trang chạy lại,
    # nên ô ASN / OSPF bên dưới sẽ không đổi theo.
    routing_protocol = st.selectbox("Giao thức định tuyến PE-CE:", ROUTING_PROTOCOLS)

    col3, col4 = st.columns(2)
    with col3:
        customer_ce_ip = st.text_input("IP của CE Router", value="192.168.10.2")
    with col4:
        customer_asn = None
        customer_ospf_process = None
        if routing_protocol == "BGP":
            customer_asn = st.number_input(
                "ASN của Khách hàng", min_value=1, max_value=65535, value=65100
            )
        elif routing_protocol == "OSPF":
            customer_ospf_process = st.number_input(
                "OSPF Process ID", min_value=1, max_value=65535, value=10
            )
        else:
            st.info(
                "Khách hàng dùng Static Route, không cần cấu hình ASN hay OSPF Process."
            )

    # Chưa bấm nút thì dừng ở đây
    if not st.button("🚀 Launch / Triển khai L3VPN"):
        return

    # ---- Từ đây trở xuống chỉ chạy khi người dùng bấm nút ----
    form = {
        "vrf": customer_vrf.strip(),
        "rd": customer_rd.strip(),
        "rt": customer_rt.strip(),
        "interface": ce_interface.strip(),
        "pe_ip": pe_ip.strip(),
        "mask": ce_mask.strip(),
        "ce_ip": customer_ce_ip.strip(),
        "protocol": routing_protocol,
        "asn": customer_asn,
        "ospf_process": customer_ospf_process,
    }
    customer, errors = validate_and_build(form)
    if errors:
        for message in errors:
            st.error(f"❌ {message}")
        return

    # Trong lúc chạy, đừng thao tác vào ô khác vì kết quả sẽ không hiển thị
    with st.spinner(
        f"⏳ Đang cấu hình {customer['name']} trên {pe_router} "
        "(nếu có người khác đang triển khai, hệ thống sẽ chờ đến lượt)..."
    ):
        ok, message, log = deploy_customer(pe_router, customer)

    if ok:
        st.success(message)
    else:
        st.error(message)
    if log:
        st.code(log, language="bash")


if __name__ == "__main__":
    main()
