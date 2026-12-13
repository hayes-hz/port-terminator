"""进程结束 - 包装 taskkill /F /PID"""
import subprocess
from dataclasses import dataclass
from typing import List

from .models import PortOccupant


@dataclass
class KillResult:
    pid: int
    process_name: str
    success: bool
    message: str


def kill_occupants(occupants: List[PortOccupant]) -> List[KillResult]:
    """
    强制结束一组进程
    返回每个进程的结果, 顺序与输入对应
    """
    results: List[KillResult] = []
    for occ in occupants:
        if occ.pid == 0:
            results.append(KillResult(
                pid=0, process_name='?',
                success=False, message='PID=0, 跳过 (系统保留进程)',
            ))
            continue
        if occ.pid in (4, 8, 16, 32, 64, 128, 256, 512, 1024, 0):
            # Windows 关键系统进程 PID, 拦截
            results.append(KillResult(
                pid=occ.pid, process_name=occ.process_name or '?',
                success=False, message=f'PID={occ.pid} 是系统关键进程, 已拦截',
            ))
            continue

        try:
            result = subprocess.run(
                ['taskkill', '/F', '/PID', str(occ.pid)],
                capture_output=True,
                text=True,
                encoding='gbk',
                errors='replace',
                timeout=10,
                creationflags=0x08000000,
            )
            output = (result.stdout + result.stderr).strip()
            if result.returncode == 0:
                results.append(KillResult(
                    pid=occ.pid, process_name=occ.process_name or '?',
                    success=True, message='已结束',
                ))
            else:
                results.append(KillResult(
                    pid=occ.pid, process_name=occ.process_name or '?',
                    success=False, message=output or f'taskkill 返回 {result.returncode}',
                ))
        except subprocess.TimeoutExpired:
            results.append(KillResult(
                pid=occ.pid, process_name=occ.process_name or '?',
                success=False, message='超时 (>10s)',
            ))
        except FileNotFoundError:
            results.append(KillResult(
                pid=occ.pid, process_name=occ.process_name or '?',
                success=False, message='taskkill 未找到, 请检查 PATH',
            ))
    return results
