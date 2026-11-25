import subprocess
import threading
import yaml
from pathlib import Path
from host_vars_io import save_host_vars, restore_host_vars, host_vars_path
from conflicts import find_conflicts

BASE_DIR = Path(__file__).resolve().parents[2]
INVENTORY_FILE = BASE_DIR / "inventory" / "hosts.yaml"
PLAYBOOK_FILE = BASE_DIR / "playbooks" / "deploy_l3vpn.yaml"
ANSIBLE_TIMEOUT = 600

__DEPLOY_LOCK = threading.Lock()
def get_deploy_lock() -> threading.Lock:
    return __DEPLOY_LOCK

def to_text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value

def join_logs(stdout, stderr):
    parts = []
    out, err = to_text(stdout), to_text(stderr)
    if out:
        parts.append("=== STDOUT ===\n" + out)
    if err:
        parts.append("=== STDERR ===\n" + err)
    return "\n\n".join(parts)

def run_playbook(pe_router):
    command = ["ansible-playbook", "-i", str(INVENTORY_FILE), str(PLAYBOOK_FILE), "--limit", f"rr_routers,{pe_router}"]
    try:
        result = subprocess.run(command, cwd=BASE_DIR, capture_output=True, text=True, check=True, timeout=ANSIBLE_TIMEOUT)
        message = "Trien khai dong bo RR va PE thanh cong! Kiem tra log ben duoi."
        return True, message, result.stdout
    except subprocess.CalledProcessError as e:
        message = "Trien khai that bai! Xem log loi ben duoi."
        return False, message, join_logs(e.stdout, e.stderr)
    except subprocess.TimeoutExpired as e:
        return (False, f"Ansible chay qua {ANSIBLE_TIMEOUT} giay nen bi dung. Cau hinh tren thiet bi co the do dang, hay kiem tra lai thiet bi.", join_logs(e.stdout, e.stderr))
    except FileNotFoundError:
        return (False, "Khong tim thay lenh 'ansible-playbook'. Hay kiem tra Ansible da duoc cai va nam trong PATH.", "")

def deploy_customer(pe_router, customer):
    path = host_vars_path(pe_router)
    with get_deploy_lock():
        existed = path.exists()
        original_text = path.read_text(encoding="utf-8") if existed else ""
        try:
            data = yaml.safe_load(original_text) or {}
        except yaml.YAMLError:
            message = f"File {path.name} bi loi cu phap YAML, hay sua tay truoc"
            return False, message, ""
        if not isinstance(data, dict):
            return False, f"File {path.name} phai co dinh dang 'khoa: gia tri'.", ""

        customers = data.get("l3vpn_customers") or []
        conflicts = find_conflicts(customer, customers)
        if conflicts:
            detail = "; ".join(conflicts)
            message = f"Trung cau hinh tren {pe_router}: {detail}. Vui long doi lai!"
            return False, message, ""

        customers.append(customer)
        data["l3vpn_customers"] = customers
        save_host_vars(path, data)

        ok, message, log = run_playbook(pe_router)
        if not ok:
            restore_host_vars(path, original_text if existed else None)
            message += "File host_vars da duoc khoi phuc nhu cu, co the thu lai"
        return ok, message, log
