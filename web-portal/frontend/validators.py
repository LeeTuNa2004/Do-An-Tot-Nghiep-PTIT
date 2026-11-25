import re
import ipaddress

VRF_NAME_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,32}")
RD_RT_PATTERN = re.compile(r"\d+:\d+")
INTERFACE_PATTERN = re.compile(r"[A-Za-z][A-Za-z]*\d+(/\d+)*(\.\d+)?")

def validate_and_build(form):
    errors = []
    if not VRF_NAME_PATTERN.fullmatch(form["vrf"]):
        errors.append("Ten VRF chi gom chu, so, '_' hoac '-', toi da 32 ki tu.")
    if not RD_RT_PATTERN.fullmatch(form["rd"]):
        errors.append("RD phai co dang so:so, vi du 65000:100.")
    if not RD_RT_PATTERN.fullmatch(form["rt"]):
        errors.append("RT phai co dang so:so, vi du 65000:100.")
    if not INTERFACE_PATTERN.fullmatch(form["interface"]):
        errors.append("Ten interface khong hop le, vi du Ethernet0/0.")

    pe_if = None
    try:
        pe_if = ipaddress.ip_interface(f"{form['pe_ip']}/{form['mask']}")
    except ValueError:
        errors.append("IP phia PE hoac Subnet Mask khong hop le.")
    ce_addr = None
    try:
        ce_addr = ipaddress.ip_address(form["ce_ip"])
    except ValueError:
        errors.append("IP cua CE Router khong hop le.")
    if pe_if is not None and ce_addr is not None:
        if ce_addr not in pe_if.network:
            errors.append("IP cua CE phai cung Subnet voi IP phia PE.")
        elif ce_addr == pe_if.ip:
            errors.append("IP cua CE khong duoc trung voi IP phia PE.")
    if errors:
        return None, errors

    customer = {
        "name": form["vrf"],
        "rd": form["rd"],
        "rt": form["rt"],
        "ce_interface": form["interface"],
        "ce_ip": f"{pe_if.ip} {pe_if.netmask}",
        "customer_ce_ip": str(ce_addr),
        "routing_protocol": form["protocol"].lower()
    }
    if form["protocol"] == "BGP":
        customer["customer_asn"] = form["asn"]
    elif form["protocol"] == "OSPF":
        customer["customer_ospf_process"] = form["ospf_process"]
    return customer, []
