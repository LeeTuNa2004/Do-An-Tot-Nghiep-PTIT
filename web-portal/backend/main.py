from fastapi import FastAPI

app = FastAPI(title="MPLS L3VPN Portal API")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "fastapi-backend"}
