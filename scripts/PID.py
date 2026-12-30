import os
import psutil
from datetime import datetime

from typing import Any


def find_process(target: str) -> list[int]:
    current_pid = os.getpid()
    pids = list()
    for process in psutil.process_iter(["pid", "name", "cmdline"]):
        if process.info["pid"] != current_pid:
            try:
                name = process.info["name"] or ""
                cmdline = " ".join(process.info["cmdline"] or [])
                if name == target or target in cmdline:
                    pids.append(process.info["pid"])
            except psutil.NoSuchProcess, psutil.AccessDenied:
                continue

    return pids


def get_process_stats(pid: int) -> dict[str, Any] | None:
    try:
        proc = psutil.Process(pid)
        with proc.oneshot():
            mem = proc.memory_info()
            io = proc.io_counters()
            return {
                "name": proc.name(),
                "status": proc.status(),
                "user": proc.username(),
                "started_at": datetime.fromtimestamp(proc.create_time()).isoformat(
                    timespec="seconds"
                ),
                "cpu_percent": proc.cpu_percent(interval=0.5),
                "ram_rss_mb": round(mem.rss / (1024 * 1024), 2),
                "ram_percent": round(proc.memory_percent(), 2),
                "threads": proc.num_threads(),
                "open_fds": proc.num_fds(),
                "read_mb": round(io.read_bytes / (1024 * 1024), 2),
                "write_mb": round(io.write_bytes / (1024 * 1024), 2)
            }
    except psutil.NoSuchProcess:
        return None
    except psutil.AccessDenied:
        return {"error": "access denied"}



__all__ = ("find_process", "get_process_stats")
