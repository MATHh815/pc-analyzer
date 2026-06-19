"""评分系统 — 5 维度加权评分 (0-100)"""
from dataclasses import dataclass

@dataclass
class ScoreResult:
    score: float        # 总评分 0-100
    level: str          # 等级
    dimensions: dict    # 各维度详情
    root_causes: list   # 根因列表

DIMENSIONS = {
    "memory":      {"name": "内存", "weight": 0.25},
    "cpu":         {"name": "CPU", "weight": 0.20},
    "disk_space":  {"name": "磁盘空间", "weight": 0.15},
    "disk_io":     {"name": "磁盘IO", "weight": 0.15},
    "bloat":       {"name": "流氓进程", "weight": 0.15},
    "startup":     {"name": "启动项", "weight": 0.10},
}

def _level(score: float) -> str:
    if score >= 90: return "流畅"
    if score >= 70: return "轻度卡顿"
    if score >= 50: return "明显卡顿"
    return "急需优化"

def score_system(data: dict) -> ScoreResult:
    dims = {}
    root_causes = []

    # 1. 内存
    mem_pct = (data.get("system") or {}).get("mem_percent", 0)
    mem_score = 100
    if mem_pct > 80: mem_score = 0; root_causes.append("内存不足(使用率>80%)")
    elif mem_pct > 60: mem_score = 50; root_causes.append("内存偏高(使用率>60%)")
    elif mem_pct > 40: mem_score = 75
    dims["memory"] = {"score": mem_score, "value": mem_pct, "unit": "%", "detail": f"内存使用 {mem_pct}%"}

    # 2. CPU
    cpu_pct = (data.get("system") or {}).get("cpu_percent")
    cpu_score = 100
    if cpu_pct is not None:
        if cpu_pct > 80: cpu_score = 0; root_causes.append("CPU持续高负载(>80%)")
        elif cpu_pct > 50: cpu_score = 50; root_causes.append("CPU负载偏高(>50%)")
        elif cpu_pct > 30: cpu_score = 75
    dims["cpu"] = {"score": cpu_score, "value": cpu_pct, "unit": "%", "detail": f"CPU {cpu_pct}%"}

    # 3. 磁盘空间
    c_drive = (data.get("disk") or {}).get("c_drive") or {}
    c_free = c_drive.get("free_gb", 0)
    disk_score = 100
    if c_free < 5: disk_score = 0; root_causes.append(f"C盘空间严重不足(仅剩{c_free}GB)")
    elif c_free < 10: disk_score = 25; root_causes.append(f"C盘空间不足({c_free}GB)")
    elif c_free < 30: disk_score = 65
    dims["disk_space"] = {"score": disk_score, "value": c_free, "unit": "GB", "detail": f"C盘剩余 {c_free}GB"}

    # 4. 磁盘 IO
    queue = (data.get("disk") or {}).get("disk_queue_length", 0)
    io_score = 100
    if queue > 4: io_score = 0; root_causes.append(f"磁盘IO严重瓶颈(队列={queue})")
    elif queue > 2: io_score = 50
    elif queue > 1: io_score = 75
    dims["disk_io"] = {"score": io_score, "value": queue, "unit": "", "detail": f"磁盘队列 {queue}"}

    # 5. 流氓进程
    bloat_count = (data.get("processes") or {}).get("bloat_count", 0)
    bloat_score = max(0, 100 - bloat_count * 15)
    if bloat_count > 0:
        root_causes.append(f"发现 {bloat_count} 个流氓进程")
    dims["bloat"] = {"score": bloat_score, "value": bloat_count, "unit": "个", "detail": f"流氓进程 {bloat_count} 个"}

    # 6. 启动项
    startup_count = (data.get("startup") or {}).get("bloat_count", 0)
    st_score = max(0, 100 - startup_count * 10)
    if startup_count > 3:
        root_causes.append(f"非必要启动项 {startup_count} 个")
    dims["startup"] = {"score": st_score, "value": startup_count, "unit": "个", "detail": f"非必要启动项 {startup_count} 个"}

    # 加权总分
    score = sum(
        dims[k]["score"] * DIMENSIONS[k]["weight"]
        for k in DIMENSIONS
    )
    score = round(max(0, min(100, score)), 1)

    return ScoreResult(
        score=score,
        level=_level(score),
        dimensions=dims,
        root_causes=list(set(root_causes)),
    )
