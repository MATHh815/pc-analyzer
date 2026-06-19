"""磁盘采集 — 空间/队列/IO"""
from ._utils import run_ps

def collect_disk() -> dict:
    # 磁盘空间
    space_script = r'''
Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" |
    ForEach-Object {
        $pct = if($_.Size -gt 0){[math]::Round(($_.Size - $_.FreeSpace)/$_.Size*100,1)}else{0}
        Write-Output "$($_.DeviceID)|$([math]::Round($_.Size/1GB,1))|$([math]::Round($_.FreeSpace/1GB,1))|$([math]::Round($_.Size/1GB - $_.FreeSpace/1GB,1))|$pct"
    }
'''
    drives_raw = run_ps(space_script)
    drives = []
    for line in drives_raw.strip().split("\n"):
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5:
            continue
        drives.append({
            "drive": parts[0],
            "total_gb": float(parts[1]),
            "free_gb": float(parts[2]),
            "used_gb": float(parts[3]),
            "used_percent": float(parts[4]),
        })

    # 磁盘队列（模拟，PowerShell 取 AvgDiskQueueLength 需性能计数器）
    queue_script = '''
$q = (Get-CimInstance Win32_PerfFormattedData_PerfDisk_LogicalDisk |
    Where-Object { $_.Name -eq "_Total" } |
    Select-Object -ExpandProperty CurrentDiskQueueLength)
Write-Output $q
'''
    queue_raw = run_ps(queue_script)
    try:
        queue_length = float(queue_raw.strip())
    except ValueError:
        queue_length = 0.0

    # C 盘剩余空间（快速参考）
    c_drive = next((d for d in drives if d["drive"].lower() == "c:"), None)

    return {
        "drives": drives,
        "c_drive": c_drive,
        "disk_queue_length": queue_length,
        "has_io_bottleneck": queue_length > 2,
    }
