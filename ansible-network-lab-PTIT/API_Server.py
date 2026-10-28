from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from L3VPN_Service import deploy_l3vpn_logic

app = FastAPI(title="MPLS L3VPN Automation & Webhook Server")

# Định nghĩa cấu trúc dữ liệu JSON mà Zabbix Webhook gửi tới
class ZabbixWebhookPayload(BaseModel):
    pe_router: str
    customer_vrf: str
    customer_rd: str
    customer_rt: str
    ce_interface: str
    ce_ip: str
    ce_mask: str
    customer_ce_ip: str
    routing_protocol: str
    customer_asn: int = 0

@app.post("/webhook/zabbix-l3vpn")
def handle_zabbix_webhook(payload: ZabbixWebhookPayload):
    # Gọi hàm xử lý cốt lõi khi có sự kiện từ Zabbix
    success, message = deploy_l3vpn_logic(
        payload.pe_router, payload.customer_vrf, payload.customer_rd,
        payload.customer_rt, payload.ce_interface, payload.ce_ip,
        payload.ce_mask, payload.customer_ce_ip, payload.routing_protocol,
        payload.customer_asn
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"status": "success", "output": message}