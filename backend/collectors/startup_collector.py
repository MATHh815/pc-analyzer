"""启动项采集 — 注册表 Run/RunOnce"""
from ._utils import run_ps

BLOAT_STARTUP = {
    "QQPCTray": "腾讯电脑管家",
    "KuGou8": "酷狗音乐",
    "LenovoUtility": "联想工具",
    "LenovoNow": "联想今日",
    "TobiiGaze": "眼动追踪",
    "WPSUpdate": "WPS 更新",
    "SogouCloud": "搜狗云",
    "SohuNews": "搜狐新闻",
    "DingTalkUpdate": "钉钉更新",
    "WeChatUpdate": "微信更新",
    "BaiduNetdisk": "百度网盘",
    "XiaoMiService": "小米服务",
}

def collect_startup() -> dict:
    script = r'''
$items = @()
$cuRun = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
if (Test-Path $cuRun) {
    $props = Get-ItemProperty $cuRun
    $props.PSObject.Properties | Where-Object { $_.MemberType -eq "NoteProperty" -and $_.Name -notlike "PS*" } | ForEach-Object {
        $items += [PSCustomObject]@{Name=$_.Name; Command=$_.Value; Source="HKCU\Run"}
    }
}
$lmRun = "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run"
if (Test-Path $lmRun) {
    $props = Get-ItemProperty $lmRun
    $props.PSObject.Properties | Where-Object { $_.MemberType -eq "NoteProperty" -and $_.Name -notlike "PS*" } | ForEach-Object {
        $items += [PSCustomObject]@{Name=$_.Name; Command=$_.Value; Source="HKLM\Run"}
    }
}
$items | ForEach-Object { "$($_.Name)|$($_.Command)|$($_.Source)" }
'''
    raw = run_ps(script)
    items = []
    for line in raw.strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = line.split("|", 2)
        if len(parts) < 2:
            continue
        name = parts[0].strip()
        cmd = parts[1].strip() if len(parts) > 1 else ""
        source = parts[2].strip() if len(parts) > 2 else "unknown"
        matched_name = None
        for bname, bdesc in BLOAT_STARTUP.items():
            if bname.lower() in name.lower():
                matched_name = bdesc
                break
        items.append({
            "name": name,
            "command": cmd,
            "source": source,
            "is_bloat": matched_name is not None,
            "bloat_desc": matched_name,
        })
    return {"startup_items": items, "total": len(items), "bloat_count": sum(1 for i in items if i["is_bloat"])}
