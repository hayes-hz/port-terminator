"""数据模型"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class PortOccupant:
    """占用某个端口的进程信息"""
    pid: int
    proto: str           # 'TCP' | 'UDP'
    local_addr: str      # 本地地址, e.g. 0.0.0.0:8080 或 [::]:8080
    remote_addr: str     # 远程地址
    state: str           # TCP 状态 (LISTENING/ESTABLISHED/...), UDP 为空
    process_name: Optional[str] = None  # 进程名, 可能为 None (权限不足)

    @property
    def port(self) -> int:
        """从 local_addr 提取端口号"""
        try:
            return int(self.local_addr.rsplit(':', 1)[-1])
        except (ValueError, IndexError):
            return 0

    def display(self) -> str:
        """人类可读的单行描述"""
        name = self.process_name or '?'
        return f"{self.proto}  {self.local_addr}  PID={self.pid}  {name}"
