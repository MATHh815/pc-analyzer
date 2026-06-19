"""建议生成 — 根据评分和根因生成优化建议"""
from engine.scorer import ScoreResult

def generate_recommendations(score_result: ScoreResult, raw_data: dict) -> list:
    recs = []
    dims = score_result.dimensions

    # 内存
    if dims.get("memory", {}).get("score", 100) < 80:
        mem_pct = dims["memory"]["value"]
        if mem_pct > 80:
            recs.append({
                "id": "mem_close_programs",
                "category": "内存",
                "priority": "high",
                "title": "关闭不必要的程序",
                "description": f"内存使用率 {mem_pct}%，建议关闭未使用的浏览器标签页、IDE、虚拟机等",
                "auto_fix": False,
            })
        recs.append({
            "id": "mem_disable_startup",
            "category": "内存",
            "priority": "medium",
            "title": "减少开机启动项",
            "description": "禁用不必要的开机自启程序以释放内存",
            "auto_fix": True,
        })

    # CPU
    if dims.get("cpu", {}).get("score", 100) < 80:
        recs.append({
            "id": "cpu_check_processes",
            "category": "CPU",
            "priority": "high",
            "title": "检查高CPU占用进程",
            "description": "查看进程列表中 CPU 占用高的程序，确认是否需要",
            "auto_fix": False,
        })

    # 磁盘空间
    if dims.get("disk_space", {}).get("score", 100) < 80:
        c_free = dims["disk_space"]["value"]
        recs.append({
            "id": "disk_cleanup",
            "category": "磁盘",
            "priority": "high" if c_free < 10 else "medium",
            "title": "磁盘清理",
            "description": f"C盘仅剩 {c_free}GB，建议运行磁盘清理或删除大文件",
            "auto_fix": False,
        })
        recs.append({
            "id": "disk_disable_hiber",
            "category": "磁盘",
            "priority": "medium",
            "title": "关闭休眠释放磁盘空间",
            "description": "休眠文件 hiberfil.sys 可能占用数 GB，'powercfg -h off' 可释放",
            "auto_fix": True,
        })

    # 流氓进程/服务
    bloat_count = dims.get("bloat", {}).get("value", 0)
    if bloat_count > 0:
        recs.append({
            "id": "bloat_disable_services",
            "category": "软件/后台",
            "priority": "high",
            "title": f"禁用 {bloat_count} 个流氓服务",
            "description": "检测到已知流氓后台服务，禁用可释放资源",
            "auto_fix": True,
        })

    # 启动项
    st_count = dims.get("startup", {}).get("value", 0)
    if st_count > 0:
        recs.append({
            "id": "startup_clean",
            "category": "软件/后台",
            "priority": "medium",
            "title": f"清理 {st_count} 个非必要启动项",
            "description": "检测到非必要开机启动项，建议禁用",
            "auto_fix": True,
        })

    # 通用
    recs.append({
        "id": "power_plan",
        "category": "系统",
        "priority": "low",
        "title": "检查电源计划",
        "description": "确保电源计划为'高性能'或'平衡'，非'节能'模式",
        "auto_fix": False,
    })

    return recs
