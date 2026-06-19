"""服务扫描 — 列出所有服务 + bloat 匹配"""
from ._utils import run_ps

BLOAT_SERVICES = {
    "AlibabaProtect": {"name": "阿里云盾", "action": "stop+disable"},
    "QQPCRtp": {"name": "腾讯电脑管家", "action": "stop+disable"},
    "TobiiALENOVOYXX0": {"name": "眼动追踪(联想)", "action": "stop+disable"},
    "ImControllerService": {"name": "Intel 驱动更新", "action": "stop+disable"},
    "UDCService": {"name": "联想更新服务", "action": "stop+disable"},
    "XTU3SERVICE": {"name": "Intel 超频服务", "action": "stop+disable"},
    "LenovoServiceAS": {"name": "联想增值服务", "action": "stop+disable"},
    "LenovoFnAndFunctionKeys": {"name": "联想功能键", "action": "stop+disable"},
    "SysMain": {"name": "SysMain (Superfetch)", "action": "stop+disable"},
    "WSearch": {"name": "Windows Search", "action": "stop+disable"},
    "PcaSvc": {"name": "Program Compatibility Assistant", "action": "stop+disable"},
}

def collect_services() -> dict:
    script = '''
Get-Service | Where-Object { $_.Status -eq "Running" } |
    ForEach-Object { "$($_.Name)|$($_.DisplayName)" } -Join "`n"
'''
    raw = run_ps(script)
    services = []
    bloat_found = []
    for line in raw.strip().split("\n"):
        if not line.strip():
            continue
        parts = line.split("|", 1)
        name = parts[0]
        display = parts[1] if len(parts) > 1 else name
        matched = BLOAT_SERVICES.get(name)
        services.append({
            "name": name,
            "display_name": display,
            "is_bloat": matched is not None,
            "bloat_info": matched,
        })
        if matched:
            bloat_found.append(name)
    return {"services": services, "total": len(services), "bloat_count": len(bloat_found), "bloat_list": bloat_found}
