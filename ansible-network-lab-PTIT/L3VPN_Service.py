# L3VPN_Service.py
import os
import yaml
import subprocess

def deploy_l3vpn_logic(pe_router, customer_vrf, customer_rd, customer_rt, ce_interface, ce_ip, ce_mask, customer_ce_ip, routing_protocol, customer_asn):
    host_var_file = f"inventory/host_vars/{pe_router}.yaml"
    
    # 1. Đọc file host_vars hiện tại
    existing_customers = []
    if os.path.exists(host_var_file):
        with open(host_var_file, "r") as f:
            data = yaml.safe_load(f)
            if data and "l3vpn_customers" in data:
                existing_customers = data["l3vpn_customers"]

    # 2. Kiểm tra trùng lặp
    for cust in existing_customers:
        if cust.get("name") == customer_vrf:
            return False, f"Lỗi: Tên VRF '{customer_vrf}' đã tồn tại trên {pe_router}!"

    # 3. Đóng gói dữ liệu mới
    new_customer = {
        "name": customer_vrf,
        "rd": customer_rd,
        "rt": customer_rt,
        "ce_interface": ce_interface,
        "ce_ip": f"{ce_ip}/{ce_mask}",
        "customer_ce_ip": customer_ce_ip,
        "routing_protocol": routing_protocol.lower(),
    }
    if routing_protocol == "BGP":
        new_customer["customer_asn"] = int(customer_asn)

    existing_customers.append(new_customer)

    # 4. Ghi file host_vars
    host_data = {"l3vpn_customers": existing_customers}
    with open(host_var_file, "w") as f:
        yaml.dump(host_data, f, sort_keys=False)

    # 5. Gọi Ansible (hoặc xử lý Webhook/API)
    try:
        cmd = [
            "ansible-playbook",
            "-i", "inventory/hosts.yaml",
            "playbook/deploy_all.yaml",
            "--limit", f"rr_routers,{pe_router}"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr