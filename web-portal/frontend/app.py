import streamlit as st

def main():
    st.set_page_config(
        page_title="MPLS L3VPN Automation Portal",
        page_icon=None,
        layout="centered"
    )
    st.title("Cong tu dong hoa MPLS L3VPN")
    st.write("Dien thong tin khach hang vao form ben duoi va nhan nut de day cau hinh tu dong xuong thiet bi qua Ansible")

    st.subheader("1. Chon Router PE")
    pe_router = st.selectbox("Chon thiet bi PE dich trong EVE-NG: ", options=["PE_1", "PE_2", "PE_3", "PE_4"])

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
    if not st.button("Trien khai cau hinh L3VPN"):
        return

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
    # customer, errors = validate_and_build(form)
    # if errors:
    #    for message in errors:
    #        st.error(f"{message}")
    #    return

    # with st.spinner(f"Dang cau hinh {customer['name']} tren {pe_router}..."):
        # ok, message, log = deploy_customer(pe_router, customer)
    # if ok:
        # st.success(message)
    # else:
        # st.error(message)
    # if log:
        # st.code(log, language="bash")

if __name__ == "__main__":
    main()
