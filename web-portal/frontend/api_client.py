import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from ansible_run import deploy_customer

def send_deploy_request(payload):
    pe_router = payload.get("pe_router", "")
    if not pe_router:
        return False, "Thieu thong tin pe_router trong payload.", ""
    customer = {}
    for key, value in payload.items():
        if key != "pe_router":
            customer[key] = value
    return deploy_customer(pe_router, customer)
