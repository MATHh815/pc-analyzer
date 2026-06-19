"""PowerShell 执行工具"""
import subprocess

def run_ps(script: str, timeout: int = 20) -> str:
    r = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", script],
        capture_output=True, timeout=timeout,
    )
    # powershell.exe 输出 GBK/CP936 编码
    try:
        return r.stdout.decode("utf-8").strip()
    except UnicodeDecodeError:
        return r.stdout.decode("gbk", errors="replace").strip()
