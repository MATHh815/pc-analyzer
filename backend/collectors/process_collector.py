"""进程采集 — TopN + 流氓标记"""
from ._utils import run_ps

BLOAT_NAMES = [
    "QQPCRtp", "QQPCTray", "AlibabaProtect",
    "AlibabaPCApp", "aliyun_assist",
    "LenovoUtility", "LenovoFunction", "LenovoNow",
    "LService", "LUpdate", "TobiiGaze",
    "TobiiRuntime", "TobiiService",
    "MacType", "WPSUpdate", "BaijiaDesktop",
    "KingsoftOfficeUpdate", "SogouCloud",
    "SogouUpdate", "SohuNews",
    "XiaoMiService", "LenovoVantage",
    "LenovoBatteryGauge", "DingTalkUpdate",
    "WeChatUpdate", "TencentDesktopMgr",
    "PConlineUpdate",
]

def collect_processes() -> dict:
    script = r'''
$procs = Get-Process | Sort-Object -Property WorkingSet64 -Descending | Select-Object -First 60
$procs | ForEach-Object {
    $cpu = "{0:N1}" -f $_.CPU
    $mem = "{0:N1}" -f ($_.WorkingSet64 / 1MB)
    Write-Output "$($_.Name)|$($_.ProcessName)|$cpu|$mem"
}
'''
    raw = run_ps(script)
    processes = []
    for line in raw.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("PS"):
            continue
        parts = line.split("|")
        if len(parts) < 4:
            continue
        name = parts[0].strip()
        pname = parts[1].strip()
        try:
            cpu = float(parts[2])
        except ValueError:
            cpu = 0
        try:
            mem_mb = float(parts[3])
        except ValueError:
            mem_mb = 0
        is_bloat = any(b.lower() in name.lower() for b in BLOAT_NAMES)
        processes.append({
            "name": name,
            "pname": pname,
            "cpu_seconds": cpu,
            "mem_mb": mem_mb,
            "is_bloat": is_bloat,
        })
    return {"processes": processes, "bloat_count": sum(1 for p in processes if p["is_bloat"])}
