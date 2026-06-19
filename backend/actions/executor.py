"""生成管理员修复脚本 (.cmd)"""
import os, datetime, pathlib

def _get_script_dir() -> str:
    d = pathlib.Path(__file__).parent.parent / "scripts"
    d.mkdir(exist_ok=True)
    return str(d)

def generate_fix_script(raw_data: dict, fix_type: str = "all") -> dict:
    """根据采集数据生成 .cmd 修复脚本"""
    lines = [
        "@echo off",
        "chcp 65001 >nul",
        'echo ========================================',
        'echo PC Analyzer — 一键优化脚本',
        f'echo 生成时间: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}',
        'echo ========================================',
        'echo.',
    ]

    # 禁用流氓服务
    services = (raw_data.get("services") or {}).get("services") or []
    bloat_services = [s for s in services if s.get("is_bloat")]
    if bloat_services and fix_type in ("all", "services"):
        lines.append('echo [服务]禁用流氓后台服务...')
        for svc in bloat_services:
            name = svc["name"]
            lines.append(f"sc stop \"{name}\" >nul 2>&1")
            lines.append(f"sc config \"{name}\" start=disabled >nul 2>&1")
            lines.append(f'echo   ✓ {name} 已禁用')
        lines.append('echo.')

    # 清理启动项
    startup = (raw_data.get("startup") or {}).get("startup_items") or []
    bloat_startup = [s for s in startup if s.get("is_bloat")]
    if bloat_startup and fix_type in ("all", "startup"):
        lines.append('echo [启动项]清理非必要启动项...')
        for item in bloat_startup:
            name = item["name"]
            if "\\Run" in item.get("source", ""):
                lines.append(f'reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run" /v "{name}" /f >nul 2>&1')
                lines.append(f'echo   ✓ {name} 已移除')
        lines.append('echo.')

    # 关闭休眠
    if fix_type in ("all", "disk"):
        lines.append('echo [磁盘]关闭休眠释放磁盘空间...')
        lines.append('powercfg -h off >nul 2>&1')
        lines.append('echo   ✓ 休眠已关闭')
        lines.append('echo.')

    # 重启提示
    lines.extend([
        'echo.',
        "echo ========================================",
        "echo 优化完成！建议重启电脑生效。",
        "echo ========================================",
        'echo.',
        "pause",
    ])

    script = "\r\n".join(lines)
    script_dir = _get_script_dir()
    path = os.path.join(script_dir, f"pc_optimize_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.cmd")
    with open(path, "w", encoding="utf-8") as f:
        f.write(script)

    return {
        "script": script,
        "path": path,
        "line_count": len(lines),
        "actions": {
            "services_disabled": len(bloat_services),
            "startup_removed": len(bloat_startup),
            "hibernate_off": fix_type in ("all", "disk"),
        },
    }
