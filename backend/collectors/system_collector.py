"""系统信息采集 — CPU/内存/启动时间"""
from ._utils import run_ps

def collect_system() -> dict:
    """采集 CPU 使用率、内存、系统启动时间"""
    script = '''
$cpu = (Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average
$os = Get-CimInstance Win32_OperatingSystem
$memTotal = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
$memFree  = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
$memUsed  = $memTotal - $memFree
$memPercent = [math]::Round(($memUsed / $memTotal) * 100, 1)
$uptime = [math]::Round((Get-Date) - $os.LastBootUpTime | Select-Object -ExpandProperty TotalHours, 1)
Write-Output "$cpu|$memTotal|$memUsed|$memFree|$memPercent|$uptime"
'''
    raw = run_ps(script)
    parts = raw.split("|")
    if len(parts) < 6:
        return {"error": f"解析失败: {raw[:200]}"}
    return {
        "cpu_percent": float(parts[0]) if parts[0] != "null" else None,
        "mem_total_gb": float(parts[1]),
        "mem_used_gb": float(parts[2]),
        "mem_free_gb": float(parts[3]),
        "mem_percent": float(parts[4]),
        "uptime_hours": float(parts[5]),
    }
