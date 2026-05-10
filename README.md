# DeepSeek Monitor

Windows 系统托盘应用，实时监控 DeepSeek API 余额和使用情况。

## 功能

- **系统托盘图标** — 图标颜色反映余额状态（绿色=正常 / 黄色=偏低 / 红色=不足）
- **左键点击** — 打开详情面板，查看余额、今日用量、7 日趋势图
- **右键菜单** — 查看详情 / 刷新余额 / 设置 / 退出
- **定时自动刷新** — 默认每 30 分钟查询一次余额（可配置）
- **今日用量** — 显示当日花费和预估 Token 消耗
- **低余额告警** — 余额低于阈值时弹出 Windows 通知
- **开机自启动** — 可选，通过注册表实现

## 截图

> 首次使用需在设置中填入 API Key

## 安装

### 前置要求

- Python 3.10+
- Windows 10/11

### 步骤

```bash
git clone https://github.com/yourname/deepseek-monitor.git
cd deepseek-monitor
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

运行后会在 Windows 任务栏右下角（系统托盘区域）出现图标。

- **左键点击**托盘图标 → 打开详情面板
- **右键点击**托盘图标 → 弹出菜单

首次使用请右键 → 设置 → 填入你的 [DeepSeek API Key](https://platform.deepseek.com/api_keys)。

## 打包为 EXE

```bash
pip install pyinstaller
pyinstaller build.spec
```

生成的 `DeepSeekMonitor.exe` 在 `dist/` 目录下，双击即可运行，无需 Python 环境。

## 项目结构

```
deepseek-monitor/
├── main.py                 # 入口
├── api_client.py           # DeepSeek API 客户端
├── config.py               # 配置管理（API Key 加密存储）
├── usage_tracker.py        # 本地用量追踪（SQLite）
├── tray_app.py             # 系统托盘核心
├── ui/
│   ├── detail_window.py    # 详情弹窗
│   └── settings_window.py  # 设置面板
├── build.spec              # PyInstaller 打包配置
├── requirements.txt
└── .gitignore
```

## 数据存储

| 文件 | 位置 | 说明 |
|------|------|------|
| 配置 | `%APPDATA%\DeepSeekMonitor\config.json` | API Key（Base64 编码）、刷新间隔、告警阈值 |
| 数据库 | `%APPDATA%\DeepSeekMonitor\usage.db` | SQLite 余额快照记录 |

## 技术栈

- **Python** — 主语言
- **pystray** — Windows 系统托盘图标
- **customtkinter** — 现代 UI 界面
- **matplotlib** — 趋势图表
- **SQLite** — 本地用量数据存储
- **PyInstaller** — 打包为独立 EXE

## API 说明

本应用调用 DeepSeek 官方余额查询接口：

```
GET https://api.deepseek.com/user/balance
Authorization: Bearer <your-api-key>
```

返回字段：`is_available`、`balance_infos`（含 `currency`、`total_balance`、`granted_balance`、`topped_up_balance`）

DeepSeek 目前未提供独立的用量查询 API，今日 Token 用量通过余额快照差值结合定价估算。

## License

MIT
