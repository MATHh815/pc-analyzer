"""根因分析 — 根据评分结果生成诊断结论"""
from .scorer import ScoreResult

def analyze(score_result: ScoreResult, raw_data: dict) -> dict:
    """综合诊断"""
    causes = score_result.root_causes

    # 按维度分类
    categories = {
        "内存": [],
        "CPU": [],
        "磁盘": [],
        "软件/后台": [],
    }

    for c in causes:
        if "内存" in c:
            categories["内存"].append(c)
        elif "CPU" in c:
            categories["CPU"].append(c)
        elif "磁盘" in c or "盘" in c:
            categories["磁盘"].append(c)
        elif "进程" in c or "启动项" in c:
            categories["软件/后台"].append(c)
        else:
            categories["软件/后台"].append(c)

    # 过滤空分类
    categories = {k: v for k, v in categories.items() if v}

    # 推荐优化优先级
    priority = []
    dims = score_result.dimensions
    if dims.get("memory", {}).get("score", 100) < 50:
        priority.append("优先释放内存 — 关闭不必要的后台进程")
    if dims.get("disk_space", {}).get("score", 100) < 50:
        priority.append("清理磁盘空间 — 删除临时文件/大文件")
    if dims.get("bloat", {}).get("score", 100) < 50:
        priority.append("清理流氓进程/服务 — 禁用不必要的后台服务")

    return {
        "level": score_result.level,
        "total_score": score_result.score,
        "categories": categories,
        "priority_actions": priority,
        "summary": (
            f"系统评分 {score_result.score} 分 — {score_result.level}。"
            f"发现 {len(causes)} 个潜在问题。"
        ),
    }
