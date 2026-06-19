<div align="center">
  <h1>🖥 PC Analyzer</h1>
  <p><strong>Windows 电脑卡顿诊断与一键优化平台</strong></p>
  <p>
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT">
    <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python">
    <img src="https://img.shields.io/badge/vue-3-green" alt="Vue 3">
    <img src="https://img.shields.io/badge/FastAPI-0.115+-brightgreen" alt="FastAPI">
  </p>
</div>

---

## 📋 简介

PC Analyzer 是一个全栈 Web 应用，**诊断 Windows 电脑卡顿根因并一键优化**。

- **后端**：FastAPI（跑在 WSL 内，通过 PowerShell 采集 Windows 宿主机数据）
- **前端**：Vue 3 + ECharts（暗色玻璃拟态 UI）
- **特性**：全自动扫描、6 维评分、根因分析、流氓进程检测、一键生成修复脚本

---

## 🏗️ 架构

```
┌─────────────────────────────────────────────────┐
│             浏览器 (Vue 3 前端)                   │
│   仪表盘  │  进程列表  │  启动项  │  报告         │
└──────────────────────┬──────────────────────────┘
                       │ REST API (HTTP)
┌──────────────────────▼──────────────────────────┐
│           FastAPI 后端 (Python)                   │
│  采集引擎 → 诊断引擎 → 建议生成 → 脚本生成        │
└──────────────────────┬──────────────────────────┘
                       │ PowerShell / WMI
┌──────────────────────▼──────────────────────────┐
│             Windows 系统 (宿主机)                  │
│   CPU · 内存 · 磁盘 · 进程 · 服务 · 启动项       │
└─────────────────────────────────────────────────┘
```

**运行模式**：FastAPI 跑在 WSL，通过 `powershell.exe` 采集 Windows 宿主机数据。浏览器直接访问前端即可。

---

## 📁 目录结构

```
pc-analyzer/
├── README.md
├── LICENSE                    # MIT 协议
├── backend/
│   ├── main.py               # FastAPI 入口 + 路由
│   ├── requirements.txt       # Python 依赖
│   ├── collectors/            # 数据采集层
│   │   ├── _utils.py          # PowerShell 执行工具
│   │   ├── system_collector   # CPU/内存/启动时间
│   │   ├── process_collector  # 进程 Top60 + 流氓标记
│   │   ├── service_collector  # 服务扫描 + bloat 匹配
│   │   ├── startup_collector  # 注册表自启项
│   │   └── disk_collector     # 磁盘空间/队列
│   ├── engine/                # 诊断分析层
│   │   ├── known_bloat.py     # 已知流氓进程/服务数据库
│   │   ├── scorer.py          # 6 维度加权评分 (0-100)
│   │   └── analyzer.py        # 根因分析 + 分类
│   └── actions/
│       ├── recommendations.py # 优化建议列表生成
│       └── executor.py        # 修复脚本生成 (.cmd)
├── frontend/
│   ├── index.html             # Vue 3 单页应用入口
│   ├── style.css              # 暗色玻璃拟态样式
│   └── assets/
│       └── main.js            # Vue 3 组件 + ECharts
└── scripts/                   # 生成的修复脚本暂存
```

---

## 🚀 快速启动

### 1. 安装依赖

```bash
cd pc-analyzer/backend
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd pc-analyzer/backend
python main.py
```

后端运行在 `http://localhost:8000`

### 3. 启动前端

```bash
cd pc-analyzer/frontend
python -m http.server 3000
```

浏览器打开 `http://localhost:3000`

---

## 📊 评分体系 (0-100)

| 维度 | 权重 | 扣分规则 |
|------|------|----------|
| 内存 | 25% | 使用率 >80% → -25, >60% → -10 |
| CPU | 20% | >80% → -20, >50% → -10 |
| 磁盘空间 | 15% | C盘 <5GB → -15, <10GB → -8 |
| 磁盘 IO | 15% | 队列 >4 → -15, >2 → -10 |
| 流氓进程 | 15% | 每个扣 15 分 |
| 启动项 | 10% | 每 1 个非必要启动项扣 10 分 |

**等级**：90-100 🟢 流畅 / 70-89 🟡 轻度卡顿 / 50-69 🟠 明显卡顿 / 0-49 🔴 急需优化

---

## 🛡️ 已知 Bloat 数据库

| 类型 | 名称 | 说明 |
|------|------|------|
| 服务 | AlibabaProtect | 阿里云盾 300-500MB |
| 服务 | QQPCRtp | 腾讯电脑管家 |
| 服务 | ImControllerService | Intel 驱动更新(非必需) |
| 服务 | UDCService | 联想更新服务 |
| 进程 | AlibabaProtect.exe | 常驻 250-300MB |
| 进程 | QQPCRtp.exe | 腾讯电脑管家 |
| 启动项 | QQPCTray | 腾讯电脑管家 |
| 启动项 | KuGou8 | 酷狗音乐 |

完整列表见 `backend/engine/known_bloat.py`

---

## 🔌 API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/scan` | 全量扫描 |
| GET | `/api/analyze` | 扫描 + 评分 + 根因 |
| GET | `/api/recommendations` | 优化建议列表 |
| POST | `/api/generate-fix` | 生成修复脚本 |
| GET | `/api/processes` | 进程 Top60 |
| GET | `/api/services` | 服务列表 + bloat 标记 |
| GET | `/api/startup` | 启动项列表 |
| GET | `/api/bloat-db` | 已知 bloat 数据库 |

---

## 🧩 前端功能

- **仪表盘** — 评分圆环、6 维指标卡片、CPU/内存占比柱状图、Top10进程排行、雷达图、磁盘饼图
- **进程表** — 按内存排序，流氓进程红色高亮，支持搜索过滤
- **启动项** — 注册表启动项列表，非必要项标记
- **报告页** — 根因分析 + 优化建议列表 + 下载修复脚本
- 每 30 秒自动刷新

---

## 📝 依赖

- `fastapi>=0.115.0`
- `uvicorn>=0.30.0`
- `pydantic>=2.0.0`

---

## 📄 协议

MIT License — 详见 [LICENSE](LICENSE)
