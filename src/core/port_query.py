"""端口查询 - 解析 netstat -ano 输出"""
import re
import subprocess
from typing import List, Dict, Optional

from .models import PortOccupant


# netstat -ano 输出格式:
#   Proto  Local Address          Foreign Address        State           PID
#   TCP    0.0.0.0:8080           0.0.0.0:0              LISTENING       1234
#   UDP    0.0.0.0:5353           *:*                                    1234
_LINE_RE = re.compile(
    r'^\s*(TCP|UDP)\s+'
    r'([\S]+)\s+'
    r'([\S]+)\s+'
    r'([\S]*)\s*'
    r'(\d+)\s*$'
)


def _run_netstat() -> str:
    """执行 netstat -ano -p TCP -p UDP, 返回 stdout 文本"""
    try:
        result = subprocess.run(
            ['netstat', '-ano', '-p', 'TCP,UDP'],
            capture_output=True,
            text=True,
            encoding='gbk',       # Windows 中文环境 netstat 输出是 GBK
            errors='replace',
            timeout=10,
            creationflags=0x08000000,  # CREATE_NO_WINDOW
        )
        return result.stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ''


def _query_process_names(pids: List[int]) -> Dict[int, Optional[str]]:
    """通过 tasklist 批量查询进程名"""
    if not pids:
        return {}
    try:
        result = subprocess.run(
            ['tasklist', '/FI', f'PID eq {pids[0]}', '/FO', 'CSV', '/NH'],
            capture_output=True,
            text=True,
            encoding='gbk',
            errors='replace',
            timeout=10,
            creationflags=0x08000000,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return {pid: None for pid in pids}

    name_map: Dict[int, Optional[str]] = {pid: None for pid in pids}
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line or 'INFO' in line:
            continue
        # CSV 格式: "name.exe","PID","SessionName","SessionNum","Mem"
        parts = line.split('","')
        if len(parts) < 2:
            continue
        try:
            name = parts[0].lstrip('"')
            pid_str = parts[1].lstrip('"').rstrip('"')
            pid = int(pid_str)
            if pid in name_map:
                name_map[pid] = name
        except (ValueError, IndexError):
            continue
    return name_map


def query_port(port: int) -> List[PortOccupant]:
    """
    查询占用指定端口的所有进程 (TCP+UDP)
    返回 PortOccupant 列表, 已按 (proto, pid) 去重
    """
    if not (1 <= port <= 65535):
        return []

    text = _run_netstat()
    if not text:
        return []

    seen = set()  # (proto, pid)
    pids_to_lookup: List[int] = []
    raw_occupants: List[PortOccupant] = []

    for line in text.splitlines():
        m = _LINE_RE.match(line)
        if not m:
            continue
        proto, local_addr, remote_addr, state, pid_str = m.groups()
        pid = int(pid_str)

        # 检查端口号
        try:
            line_port = int(local_addr.rsplit(':', 1)[-1])
        except (ValueError, IndexError):
            continue
        if line_port != port:
            continue

        key = (proto, pid)
        if key in seen:
            continue
        seen.add(key)

        raw_occupants.append(PortOccupant(
            pid=pid, proto=proto, local_addr=local_addr,
            remote_addr=remote_addr, state=state or '',
        ))
        pids_to_lookup.append(pid)

    if not raw_occupants:
        return []

    # 批量查进程名
    name_map = _query_process_names(pids_to_lookup)
    for occ in raw_occupants:
        occ.process_name = name_map.get(occ.pid)
    return raw_occupants
