"""已知流氓进程/服务数据库"""
BLOAT_DB = {
    "services": [
        {"name": "AlibabaProtect", "display": "阿里云盾", "action": "sc_stop+disable",
         "risk": "常驻300-500MB内存，持续网络连接"},
        {"name": "QQPCRtp", "display": "腾讯电脑管家实时保护", "action": "sc_stop+disable",
         "risk": "腾讯电脑管家后台服务"},
        {"name": "QQPCCheck", "display": "腾讯电脑管家检查", "action": "sc_stop+disable",
         "risk": "腾讯电脑管家后台"},
        {"name": "TobiiALENOVOYXX0", "display": "眼动追踪(联想)", "action": "sc_stop+disable",
         "risk": "联想笔记本眼动追踪，非必需"},
        {"name": "ImControllerService", "display": "Intel 驱动更新", "action": "sc_stop+disable",
         "risk": "Intel ME 控制器，非必需"},
        {"name": "UDCService", "display": "联想更新服务", "action": "sc_stop+disable",
         "risk": "联想增值服务"},
        {"name": "XTU3SERVICE", "display": "Intel 超频服务", "action": "sc_stop+disable",
         "risk": "非超频用户可禁"},
        {"name": "LenovoServiceAS", "display": "联想增值服务", "action": "sc_stop+disable",
         "risk": "联想后台服务"},
        {"name": "SysMain", "display": "SysMain (Superfetch)", "action": "sc_stop+disable",
         "risk": "旧版预加载服务，SSD 用户收益甚微"},
    ],
    "startup": [
        {"name": "QQPCTray", "display": "腾讯电脑管家", "action": "reg_del:HKCU\\Run",
         "risk": "QQ 电脑管家托盘常驻"},
        {"name": "LenovoFnAndFunctionKeys", "display": "联想功能键", "action": "reg_del:HKCU\\Run",
         "risk": "按需保留"},
        {"name": "LenovoUtility", "display": "联想工具", "action": "reg_del:HKCU\\Run",
         "risk": "常驻系统托盘"},
        {"name": "WPSUpdate", "display": "WPS 更新", "action": "reg_del",
         "risk": "WPS 后台更新"},
    ],
    "processes": [
        {"name": "AlibabaProtect.exe", "display": "阿里云盾", "risk": "常驻250-300MB"},
        {"name": "QQPCRtp.exe", "display": "腾讯电脑管家", "risk": "实时监控进程"},
        {"name": "vmmemWSL", "display": "WSL 内存", "risk": "关联 WSL 虚拟机"},
    ],
}

def get_known_bloat() -> dict:
    return BLOAT_DB

def match_bloat(name: str) -> dict | None:
    """模糊匹配 bloat 条目"""
    nl = name.lower()
    for cat, items in BLOAT_DB.items():
        for item in items:
            if item["name"].lower() in nl or nl in item["name"].lower():
                return {**item, "category": cat}
    return None
