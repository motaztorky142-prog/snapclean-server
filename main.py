import subprocess
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class LinkRequest(BaseModel):
    url: str

@app.get("/")
def home():
    return {"status": "online", "message": "SnapClean server is running"}

@app.post("/api/info")
def get_info(req: LinkRequest):
    if not req.url.strip():
        raise HTTPException(status_code=400, detail="الرابط مطلوب")
    try:
        cmd = ["yt-dlp", "-j", "--no-warnings", req.url]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if res.returncode != 0:
            raise HTTPException(status_code=400, detail=res.stderr.strip() or "تعذر جلب البيانات")
        return {"raw": res.stdout}
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="انتهت مهلة الاتصال")
