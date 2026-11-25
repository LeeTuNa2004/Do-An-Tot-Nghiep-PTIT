import streamlit as st
from validators import validate_and_build
from api_client import send_deploy_request

def khoi_tao_state() -> None:
    if "nhat_ki_trien_khai" not in st.session_state:
        st.session_state["nhat_ki_trien_khai"] = []

def render_cau_hinh() -> None:
    st.write("Dien thong tin khach hang vao form ben duoi va nhan nut de day cau hinh xuong thiet bi qua Ansible")
    st.subheader("1. Chon Router PE")
    pe_router = st.selectbox("Chon thiet bi PE dich trong EVE-NG: ", options=["pe_1", "pe_2", "pe_3", "pe_4"])
    
    st.subheader("2. Thong tin VRF & Khach hang")
    cot_1, cot_2 = st.columns(2)
    with cot_1:
        customer_vrf = st.text_input("Ten VRF / Khach hang")
        customer_rd = st.text_input("Route Distinguisher (RD)")
        customer_rt = st.text_input("Route Target (RT)")
    with cot_2:
        ce_interface = st.text_input("Interface ket noi toi CE")
        pe_ip = st.text_input("IP Interface PE (nhin xuong CE)")
        ce_mask = st.text_input("Subnet mask")
    
    st.subheader("3. Thong tin dinh tuyen phia CE")
    routing_protocol = st.selectbox("Giao thuc dinh tuyen PE-CE:", options=["BGP", "OSPF", "Static Routing"])
    cot_3, cot_4 = st.columns(2)
    with cot_3:
        customer_ce_ip = st.text_input("IP cua CE Router")
    with cot_4:
        customer_asn = None
        customer_ospf_process = None
        if routing_protocol == "BGP":
            customer_asn = st.number_input("ASN cua khach hang", min_value=1, max_value=65535, value=65100)
        elif routing_protocol == "OSPF":
            customer_ospf_process = st.number_input("OSPF Process ID", min_value=1, max_value=65535, value=10)
        else:
            st.info("Khach hang dung Static Route, khong can chon ASN hay OSPF Process")
    
    if st.button("Trien khai cau hinh L3VPN"):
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
            "ospf_process": customer_ospf_process
        }
        customer, errors = validate_and_build(form)
        if errors:
            for message in errors:
                st.error(f"{message}")
            return
        payload = {
            "pe_router": pe_router,
            **customer,
        }
        with st.spinner(f"Dang cau hinh {customer['name']} tren {pe_router}..."):
            ok, message, log = send_deploy_request(payload)
        if ok:
            st.success(message)
        else:
            st.error(message)
        if log:
            st.code(log, language="bash")
        with st.spinner(f"Dang chuan bi trien khai {customer['name']} tren {pe_router}..."):
            st.session_state["nhat_ki_trien_khai"].append({
                "PE": pe_router,
                "VRF": customer["name"] or "(chua nhap)",
                "Giao thuc": form["protocol"],
                "Trang thai": "Thanh cong" if ok else "That bai"
            })
        st.success("Da gom thanh cong! Kiem tra du lieu dau vao ben duoi")
        st.json(payload)

def render_giam_sat() -> None:
    st.subheader("Tac vu giam sat")
    st.info("Khu vuc hien thi du lieu giam sat")
    du_lieu_mau = [
        {"Thiet bi": "RR", "Log - Trang thai": "up"},
        {"Thiet bi": "P_1", "Log - Trang thai": "down"},
        {"Thiet bi": "PE_1", "Log - Trang thai": "admin-down"}
    ]
    st.dataframe(du_lieu_mau, width="stretch")

def render_nhat_ki() -> None:
    st.subheader("Nhat ki trien khai")
    nhat_ki = st.session_state["nhat_ki_trien_khai"]        
    if nhat_ki:
        st.dataframe(st.session_state["nhat_ki_trien_khai"], width="stretch")
    else:
        st.caption("Chua co lich su trien khai cau hinh.")
                
    if st.button("Xoa nhat ki"):
        st.session_state["nhat_ki_trien_khai"] = []
        st.rerun()
        st.success("Da xoa nhat ki!")
    
def main() -> None:
    st.set_page_config(
        page_title="MPLS L3VPN Automation Portal",
        page_icon=None,
        layout="centered"
    )
    khoi_tao_state()
    st.title("Cong tu dong hoa MPLS L3VPN")

    st.sidebar.header("Dashboard")
    che_do = st.sidebar.radio("Chon che do hien thi: ", ["Cau hinh", "Giam sat", "Nhat ki trien khai"])
    if che_do == "Cau hinh":
        render_cau_hinh()
    elif che_do == "Giam sat":
        render_giam_sat()
    elif che_do == "Nhat ki trien khai":
        render_nhat_ki()

if __name__ == "__main__":
    main()
