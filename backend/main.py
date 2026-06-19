"""
PC Analyzer — FastAPI 后端

诊断 Windows 卡顿根因并一键优化。
跑在 WSL，通过 PowerShell 采集 Windows 宿主机数据。
"""
import os, sys, json, time
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent))

from collectors import (
    collect_system, collect_processes, collect_services,
    collect_startup, collect_disk,
)
from engine import score_system, analyze, get_known_bloat
from actions import generate_recommendations, generate_fix_script

# ── 全局缓存 ──
_last_scan: dict | None = None
_last_scan_time: float = 0
_CACHE_TTL = 10  # 秒

def _get_or_scan(force: bool = False) -> dict:
    global _last_scan, _last_scan_time
    now = time.time()
    if not force and _last_scan and (now - _last_scan_time) < _CACHE_TTL:
        return _last_scan
    _last_scan = {
        "system": collect_system(),
        "processes": collect_processes(),
        "services": collect_services(),
        "startup": collect_startup(),
        "disk": collect_disk(),
    }
    _last_scan_time = now
    return _last_scan

# ── App ──
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="PC Analyzer API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# ── 模型 ──
class ScheduleRequest(BaseModel):
    interval_minutes: int = 30
    push_wechat: bool = False

# ── API ──

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/scan")
def scan():
    """全量扫描，返回所有原始数据"""
    return _get_or_scan(force=True)

@app.get("/api/analyze")
def analyze_endpoint():
    """扫描 + 诊断，返回评分和根因"""
    raw = _get_or_scan(force=True)
    sr = score_system(raw)
    diag = analyze(sr, raw)
    return {
        "score": sr.score,
        "level": sr.level,
        "dimensions": {k: v for k, v in sr.dimensions.items()},
        "root_causes": sr.root_causes,
        "analysis": diag,
    }

@app.get("/api/recommendations")
def recommendations():
    """返回优化建议列表"""
    raw = _get_or_scan(force=True)
    sr = score_system(raw)
    recs = generate_recommendations(sr, raw)
    return {
        "score": sr.score,
        "level": sr.level,
        "recommendations": recs,
        "count": len(recs),
    }

@app.post("/api/generate-fix")
def generate_fix(fix_type: str = "all"):
    """生成管理员修复脚本"""
    raw = _get_or_scan()
    result = generate_fix_script(raw, fix_type)
    return result

@app.get("/api/processes")
def processes():
    """进程 TopN"""
    return collect_processes()

@app.get("/api/services")
def services():
    """服务列表 + bloat 标记"""
    return collect_services()

@app.get("/api/startup")
def startup():
    """启动项列表"""
    return collect_startup()

@app.get("/api/bloat-db")
def bloat_db():
    """已知 bloat 数据库"""
    return get_known_bloat()

@app.post("/api/schedule-scan")
def schedule_scan(req: ScheduleRequest):
    """设置定时扫描（返回命令，实际定时需 Hermes cron 配合）"""
    cmd = f"every {req.interval_minutes}m"
    return {
        "status": "ok",
        "schedule": cmd,
        "note": "在 Hermes 中用 cronjob 工具设置定时任务",
        "command": f"hermes cron create '{cmd}' --prompt '扫描 PC 健康并推送结果'",
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
