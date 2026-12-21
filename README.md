# 端口终结者 (Port Terminator)

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

一键查询/结束占用端口的 Windows 桌面工具, 基于 PyQt5。

## 功能

- 🔍 一键查询：输入端口号, 显示所有占用进程 (TCP + UDP)
- ⚡ 一键结束：弹确认框后强制 `taskkill /F /PID`
- 🛡️ 保护关键系统进程 (PID 0/4/8/16/...)
- 🎨 紫色主题 UI, 复刻「端口终结者 v1.1」观感
- ⌨️ Enter 快速查询, 操作全程不卡 UI (QThread)

## 运行环境

- Windows 10 / 11
- Python 3.8+ (推荐 3.10+)
- PyQt5 5.15+

## 安装

```bash
cd D:\Contents\ABC\Mythought\port-terminator
pip install -r requirements.txt
```

## 启动

```bash
python -m src
```

## 项目结构

```
port-terminator/
├── requirements.txt
├── README.md
└── src/
    ├── __init__.py
    ├── __main__.py          # python -m src 入口
    ├── app.py                # QApplication 装配
    ├── core/
    │   ├── models.py         # PortOccupant 数据类
    │   ├── port_query.py     # netstat 解析 + tasklist 查进程名
    │   └── process_kill.py   # taskkill /F /PID 包装
    └── ui/
        ├── main_window.py    # 主窗口 (QThread 异步)
        └── styles.py         # QSS 紫色主题
```

## 实现要点

| 模块 | 关键点 |
|---|---|
| 端口查询 | `netstat -ano -p TCP,UDP` → 正则解析, GBK 解码 |
| 进程名 | `tasklist /FI "PID eq xxx" /FO CSV /NH` 查首个 PID |
| 杀进程 | `taskkill /F /PID <pid>`, 拦截关键系统 PID |
| 异步 | `QueryWorker` / `KillWorker` 两个 QThread |
| 保护 | PID 0/4/8/16/... 视为系统关键, 直接拒绝 |

## 已知限制

- 仅 Windows (依赖 `netstat` / `tasklist` / `taskkill`)
- 进程名查询在权限不足时可能返回 `?` (但仍可杀)
- UI 主题为紫色, 不支持切换

## 正式版打包

项目已包含正式版图标、版本信息和可复用构建流程：

```bash
cd D:\Contents\ABC\Mythought\port-terminator
python tools\generate_icon.py
python -m PyInstaller --noconfirm --clean --onefile --windowed \
  --name port-terminator \
  --icon assets\port-terminator.ico \
  --version-file version_info.txt \
  --paths . \
  --distpath dist --workpath build --specpath . \
  src\__main__.py
```

输出文件：`dist\port-terminator.exe`。

版本元数据：`1.1.0`，产品名：`端口终结者`。

## 后续可选

- 支持 IPv6 地址显示优化
- 支持进程右键查看详情 (路径/启动时间/命令行)
