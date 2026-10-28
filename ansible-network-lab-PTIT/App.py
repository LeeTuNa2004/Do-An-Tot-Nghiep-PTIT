import streamlit as st
from L3VPN_Service import deploy_l3vpn_logic

st.set_page_config(page_title="MPLS L3VPN Automation Portal", page_icon="🌐", layout="centered")
st.title("🌐 Cổng Tự Động Hóa MPLS L3VPN")

with st.form("l3vpn_form"):
    pe_router = st.selectbox("Chọn thiết bị PE đích trong EVE-NG:", ["pe_1", "pe_2", "pe_3", "pe_4"])
    customer_vrf = st.text_input("Tên VRF / Khách hàng", value="KH_ABC")
    customer_rd = st.text_input("Route Distinguisher (RD)", value="65000:100")
    customer_rt = st.text_input("Route Target (RT)", value="65000:100")
    ce_interface = st.text_input("Interface kết nối CE", value="Ethernet0/1")
    ce_ip = st.text_input("IP Interface PE", value="192.168.10.1")
    ce_mask = st.text_input("Subnet Mask", value="255.255.255.0")
    routing_protocol = st.selectbox("Giao thức định tuyến PE-CE:", ["BGP", "Static"])
    customer_ce_ip = st.text_input("IP của CE Router", value="192.168.10.2")
    customer_asn = st.number_input("ASN của Khách hàng", value=65100)

    submitted = st.form_submit_button("🚀 Launch / Triển khai L3VPN")

    if submitted:
        success, message = deploy_l3vpn_logic(
            pe_router, customer_vrf, customer_rd, customer_rt,
            ce_interface, ce_ip, ce_mask, customer_ce_ip,
            routing_protocol, customer_asn
        )
        if success:
            st.success("🎉 Triển khai thành công!")
            st.code(message, language="bash")
        else:
            st.error(message)