# AI Stock Screener Backend

AI自动选股系统后端服务，基于FastAPI + SQLite + AKShare构建。

## 功能特性

- 📊 **多市场支持**：A股、港股、美股
- 📈 **技术分析**：均线、MACD、RSI、KDJ、布林带等指标
- 💰 **基本面分析**：PE、PB、ROE、营收增长等财务指标
- 🎯 **情绪分析**：基于新闻的AI情绪分析（DeepSeek）
- 🔍 **智能选股**：综合评分 + 多策略筛选
- ⏰ **定时任务**：自动更新数据和计算评分

## 技术栈

- FastAPI 0.115.0
- SQLAlchemy 2.0.35
- AKShare 1.14+
- Pandas + Pandas-TA
- APScheduler
- OpenAI SDK (for DeepSeek)

## 快速开始

### 1. 环境要求

- Python 3.8+
- pip

### 2. 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
# 复制配置文件
cp .env.example .env

# 编辑.env文件，填入DeepSeek API密钥
nano .env
```

`.env` 配置示例：
```
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DATABASE_URL=sqlite:///./data/stocks.db
```

### 4. 启动服务

**方式一：使用启动脚本**
```bash
chmod +x start.sh
./start.sh
```

**方式二：直接运行**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 访问API

- API文档：http://localhost:8000/docs
- ReDoc文档：http://localhost:8000/redoc
- 健康检查：http://localhost:8000/health

## API接口

### 股票管理
- `GET /api/v1/stocks` - 获取股票列表（分页）
- `GET /api/v1/stocks/{symbol}` - 获取股票详情

### 市场行情
- `GET /api/v1/market/realtime` - 实时行情
- `GET /api/v1/market/kline/{symbol}` - K线数据
- `GET /api/v1/market/overview` - 市场概览

### 选股
- `POST /api/v1/screener/run` - 执行选股
- `GET /api/v1/screener/history` - 选股历史

### 技术分析
- `GET /api/v1/technical/{symbol}/indicators` - 技术指标
- `GET /api/v1/technical/{symbol}/signals` - 技术信号

### 情绪分析
- `GET /api/v1/sentiment/{symbol}` - 情绪分析
- `GET /api/v1/sentiment/trend/{symbol}` - 情绪趋势

### 设置
- `GET /api/v1/settings` - 获取设置
- `PUT /api/v1/settings` - 更新设置

## 定时任务

系统会自动执行以下定时任务：

- **每天18:00**：更新股票列表
- **每天18:10**：更新行情数据
- **每天18:30**：更新技术指标
- **每天19:00**：计算综合评分

## 项目结构

```
backend/
├── app/
│   ├── api/v1/          # API路由
│   ├── core/            # 核心配置和常量
│   ├── models/          # 数据库模型
│   ├── schemas/         # Pydantic Schemas
│   ├── services/        # 业务逻辑
│   ├── tasks/           # 定时任务
│   ├── utils/           # 工具函数
│   ├── config.py        # 配置管理
│   ├── database.py      # 数据库连接
│   └── main.py          # 应用入口
├── data/                # SQLite数据库文件
├── requirements.txt     # Python依赖
├── .env.example         # 环境变量示例
└── start.sh            # 启动脚本
```

## 开发说明

### 数据库

项目使用SQLite，首次启动会自动创建数据库和表结构。

### 日志

日志输出到控制台，级别为INFO。

### 测试

```bash
# 运行测试（需要安装pytest）
pytest
```

## 注意事项

1. **DeepSeek API**：情绪分析需要配置DeepSeek API密钥，如未配置将降级到关键词匹配
2. **数据源**：使用AKShare获取数据，请遵守相关使用协议
3. **请求频率**：建议控制API请求频率，避免被数据源限流
4. **数据更新**：定时任务在18:00后执行，确保获取当日收盘数据

## 许可证

MIT License

## 联系方式

如有问题，请提Issue。
