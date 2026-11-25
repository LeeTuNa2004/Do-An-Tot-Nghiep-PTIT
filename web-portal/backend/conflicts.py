def find_conflicts(new_customer, existing_customers):
    conflicts = []
    for old in existing_customers:
        old_name = old.get("name")
        if old_name == new_customer["name"]:
            conflicts.append(f"Ten VRF '{old_name}' da ton tai")
        old_interface = str(old.get("ce_interface", ""))
        if old_interface.lower() == new_customer["ce_interface"].lower():
            conflicts.append(f"Interface {old_interface} dang duoc khach hang '{old_name}' su dung")
        if old.get("rd") == new_customer["rd"]:
            conflicts.append(f"RD {old.get('rd')} dang duoc khach hang '{old_name}' su dung")
    return conflicts
