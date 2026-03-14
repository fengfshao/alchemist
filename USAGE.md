# 大市值股票数据收集系统 - 使用说明

## 问题修复

已修复代理错误问题：`ProxyError('Unable to connect to proxy')`

## 快速开始

### 1. 测试模式（验证功能）
```bash
cd stocks
python3 collect_sample_stocks.py --test
```
收集5只股票的5个交易日数据，快速验证功能。

### 2. 快速模式（常用）
```bash
python3 collect_sample_stocks.py --quick
```
收集20只流通市值最大股票的120个交易日数据。

### 3. 完整模式（全量收集）
```bash
python3 collect_sample_stocks.py --full
```
收集所有流通市值大于100亿的股票（约300-500只）的120个交易日数据。
**注意：** 这需要1-2小时。

## 自定义参数

### 基本参数
```bash
# 收集50只股票的60个交易日数据
python3 collect_sample_stocks.py --n 60 --limit 50

# 提高市值门槛到500亿元
python3 collect_sample_stocks.py --min-cap 500

# 增量更新（跳过已存在的文件）
python3 collect_sample_stocks.py --skip-existing
```

### 参数说明
- `--n`: 交易日数量（默认120）
- `--min-cap`: 最小流通市值，单位亿元（默认100）
- `--limit`: 限制股票数量，0表示无限制（默认0）
- `--skip-existing`: 跳过已存在的文件，用于增量更新

## 输出文件

### 数据目录：`sample/`
```
sample/
├── 000001.SZ_平安银行_daily_120d_latest.csv
├── 600036.SH_招商银行_daily_120d_latest.csv
├── ...
├── summary_fixed.json          # 收集汇总信息
└── minute/                     # 分钟数据目录（预留）
```

### 文件格式
- CSV文件：包含指定数量的交易日数据
- 每文件：表头 + n行数据（n为交易日数量）
- 数据列：日期、开盘、收盘、最高、最低、成交量、成交额等

### 汇总文件 `summary_fixed.json`
包含：
- 收集时间、参数设置
- 股票总数、成功数、失败数
- 详细的股票列表（代码、名称、流通市值）
- 用时统计

## 故障排除

### 1. 代理错误（已修复）
如果遇到代理错误，脚本会自动：
- 设置`NO_PROXY`环境变量
- 使用备用股票列表
- 增加重试机制

### 2. 网络问题
- 自动重试3次
- 指数退避等待（1s, 2s, 4s）
- 提供备用股票列表

### 3. API限制
- 请求间隔：1秒/股票
- 错误处理：记录并继续下一只股票
- 进度显示：实时显示剩余时间

## 扩展使用

### 定时任务
```bash
# 每天下午6点增量更新
0 18 * * * cd /path/to/stocks && python3 collect_sample_stocks.py --skip-existing
```

### 数据分析
```python
import pandas as pd
import json

# 读取汇总信息
with open('sample/summary_fixed.json', 'r') as f:
    summary = json.load(f)

# 读取股票数据
df = pd.read_csv('sample/000001.SZ_平安银行_daily_120d_latest.csv')
print(f"数据行数: {len(df)}")
print(f"日期范围: {df['日期'].min()} 到 {df['日期'].max()}")
```

### 批量处理
```bash
# 按市值分段收集
python3 collect_sample_stocks.py --min-cap 1000 --limit 50    # 千亿市值
python3 collect_sample_stocks.py --min-cap 500 --limit 100    # 五百亿市值
python3 collect_sample_stocks.py --min-cap 100 --limit 200    # 百亿市值
```

## 文件说明

### 核心文件
- `collect_sample_stocks.py` - 主脚本（推荐使用）
- `collect_all_large_cap_fixed.py` - 修复版本的核心逻辑
- `stock_data_collector.py` - 基础数据收集器

### 配置文件
- `sample_config_fixed.json` - 当前使用的股票配置
- `stocks_config.json` - 原始股票配置（备份）

### 日志文件
- `large_cap_fixed.log` - 详细运行日志
- 控制台输出 - 实时进度信息

## 注意事项

1. **运行时间**：完整模式需要1-2小时，请合理安排时间
2. **网络要求**：需要访问akshare API，确保网络畅通
3. **存储空间**：每只股票约50-100KB，500只约25-50MB
4. **数据更新**：使用`--skip-existing`进行增量更新，避免重复下载
5. **错误处理**：错误会记录在日志中，不会中断整个流程

## 版本历史

- **v1.0** (2026-03-13): 初始版本，支持流通市值筛选
- **v1.1** (2026-03-13): 修复代理错误问题
- **v1.2** (2026-03-13): 增加重试机制和备用股票列表
- **v1.3** (2026-03-13): 优化进度显示和错误处理

## 技术支持

如果遇到问题：
1. 查看日志文件：`large_cap_fixed.log`
2. 检查网络连接
3. 更新akshare库：`pip install akshare --upgrade`
4. 使用测试模式验证功能

## 成功验证

运行测试模式验证系统正常工作：
```bash
cd stocks
python3 collect_sample_stocks.py --test
```
预期输出：生成5个CSV文件，每个文件包含5行交易日数据。