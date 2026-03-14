# 大市值股票数据收集系统

## 功能概述

本系统用于筛选A股流通市值大于100亿的股票，并自动收集这些股票的日线数据，保存到`sample`目录中。

## 文件结构

```
stocks/
├── stock_data_collector.py    # 基础数据收集器
├── collect_all_large_cap.py   # 大市值股票收集主脚本
├── sample/                    # 数据保存目录
│   ├── *.csv                 # 各股票日线数据文件
│   ├── summary.json          # 收集汇总信息
│   └── minute/               # 分钟数据目录（可选）
├── sample_config.json        # 样本股票配置
└── large_cap_full.log       # 运行日志
```

## 使用方法

### 1. 基本使用（收集所有流通市值>100亿的股票）
```bash
cd stocks
python3 collect_all_large_cap.py --n 120
```

### 2. 限制股票数量（例如只收集前50只）
```bash
python3 collect_all_large_cap.py --n 120 --limit 50
```

### 3. 调整流通市值阈值（例如>500亿）
```bash
python3 collect_all_large_cap.py --n 120 --min-cap 500
```

### 4. 跳过已存在的文件（增量更新）
```bash
python3 collect_all_large_cap.py --n 120 --skip-existing
```

### 5. 快速测试（只收集5个交易日，5只股票）
```bash
python3 collect_all_large_cap.py --n 5 --limit 5
```

## 参数说明

- `--n`: 交易日数量，默认120
- `--min-cap`: 最小流通市值（亿元），默认100
- `--limit`: 限制股票数量，0表示无限制
- `--skip-existing`: 跳过已存在的文件，用于增量更新

## 输出文件说明

### 数据文件
每个股票生成一个CSV文件，命名格式：
```
{股票代码}_{股票名称}_daily_{n}d_latest.csv
```
示例：`000001.SZ_平安银行_daily_120d_latest.csv`

文件包含指定数量的交易日数据，按日期升序排列。

### 汇总文件
`summary.json`包含以下信息：
- 收集时间
- 参数设置
- 股票总数、成功数、失败数
- 总用时
- 详细的股票列表（包含代码、名称、流通市值）

### 配置文件
`sample_config.json`包含股票列表和目录配置，可用于其他脚本。

## 技术实现

### 股票筛选逻辑
1. 使用akshare获取所有A股实时行情数据
2. 识别流通市值列（支持多种列名）
3. 筛选流通市值大于指定阈值的股票
4. 标准化股票代码格式（添加.SH/.SZ/.BJ后缀）

### 数据收集逻辑
1. 使用修改后的`StockDataCollector`类
2. 支持自定义数据目录（sample目录）
3. 自动处理交易日与自然日的转换
4. 包含错误处理和重试机制

### 性能优化
- 请求间隔：1秒/股票，避免API限制
- 进度显示：实时显示剩余时间和进度
- 增量更新：支持跳过已存在文件
- 日志记录：详细记录运行过程

## 注意事项

1. **运行时间**：收集所有流通市值>100亿的股票（约300-500只）需要1-2小时
2. **网络要求**：需要稳定的网络连接访问akshare API
3. **数据完整性**：如果API请求失败，会记录错误并继续处理下一只股票
4. **存储空间**：每只股票120个交易日约占用50-100KB，500只股票约25-50MB

## 扩展功能

### 定时运行
可以使用cron定时运行：
```bash
# 每天下午6点运行
0 18 * * * cd /path/to/stocks && python3 collect_all_large_cap.py --n 120 --skip-existing
```

### 与其他系统集成
- 使用`sample_config.json`作为其他分析工具的输入
- 将`summary.json`用于监控和数据质量检查
- 扩展支持分钟数据、财务数据等其他数据类型

## 故障排除

### 常见问题
1. **akshare API变化**：如果获取股票列表失败，可能需要更新akshare版本或调整列名识别逻辑
2. **网络超时**：增加请求间隔时间（修改代码中的`time.sleep()`）
3. **内存不足**：使用`--limit`参数限制处理数量

### 日志查看
```bash
# 查看详细日志
tail -f large_cap_full.log

# 查看错误信息
grep -i error large_cap_full.log
```

## 更新历史

- 2026-03-13: 初始版本，支持流通市值筛选和日线数据收集
- 修复了交易日与自然日的转换问题
- 优化了文件名格式（使用d代替nd）
- 增加了进度显示和错误处理