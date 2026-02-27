# AI Stock Screener (AI 智能选股工具)

基于多因子量化筛选、技术形态识别和 AI 舆情分析的智能选股系统，覆盖 A 股、港股和美股市场。

## 功能特性

- **多因子量化筛选** — PE/PB/ROE/营收增速/换手率等基本面因子，Z-Score 标准化 + 行业中性化
- **技术形态识别** — MA/MACD/RSI/KDJ/BOLL 指标计算与信号检测（金叉/死叉/突破）
- **AI 舆情分析** — 基于 DeepSeek API 对新闻进行 NLP 情感打分，附带关键词回退策略
- **综合评分排序** — 三大策略加权融合，输出 TOP N 精选股票
- **可视化前端** — Dashboard 市场概览、Screener 筛选器、个股详情、系统设置

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.11+, FastAPI, SQLAlchemy, SQLite |
| 数据源 | AKShare (K 线 / 基本面 / 新闻), 新浪实时行情 |
| AI | DeepSeek API (sentiment analysis) |
| 前端 | React 19, TypeScript, Vite, Tailwind CSS |
| 图表 | lightweight-charts (K 线), Recharts (统计图) |
| 状态管理 | Zustand |

## 目录结构

```
ai-stock-screener/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST API endpoints
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── schemas/         # Pydantic request/response
│   │   ├── services/        # 核心业务逻辑
│   │   ├── tasks/           # APScheduler 定时任务
│   │   ├── utils/           # 工具函数
│   │   ├── config.py        # 配置
│   │   ├── database.py      # 数据库初始化
│   │   └── main.py          # FastAPI 入口
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # UI / 图表 / 业务组件
│   │   ├── pages/           # Dashboard / Screener / StockDetail / Settings
│   │   ├── services/        # Axios API 封装
│   │   ├── store/           # Zustand 状态管理
│   │   └── types/           # TypeScript 类型定义
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 快速开始

### 1. 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 配置环境变量（可选，用于 AI 舆情分析）
export DEEPSEEK_API_KEY=your_api_key

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API 文档: http://localhost:8000/docs

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173

### 3. 环境变量

| 变量 | 说明 | 默认值 |
|---|---|---|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 | — |
| `DEEPSEEK_BASE_URL` | DeepSeek API 地址 | `https://api.deepseek.com` |
| `DATABASE_URL` | 数据库连接串 | `sqlite:///./stock_screener.db` |

## API 端点

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/v1/stocks` | 股票列表（分页 + 市场过滤） |
| GET | `/api/v1/stocks/{symbol}` | 个股详情 |
| GET | `/api/v1/stocks/{symbol}/kline` | K 线数据 |
| GET | `/api/v1/market/overview` | 市场概览统计 |
| GET | `/api/v1/market/today-picks` | 今日精选 TOP 10 |
| POST | `/api/v1/screener/run` | 运行选股筛选 |
| GET | `/api/v1/screener/history` | 筛选历史 |
| GET | `/api/v1/technical/{symbol}/indicators` | 技术指标 |
| GET | `/api/v1/technical/{symbol}/signals` | 技术信号 |
| GET | `/api/v1/sentiment/{symbol}` | 舆情分析 |
| GET | `/api/v1/sentiment/{symbol}/trend` | 舆情趋势 |

## License

MIT
