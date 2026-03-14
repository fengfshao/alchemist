# 大市值股票数据收集

## 功能
获取A股流通市值大于100亿的所有股票，并使用现有代码获取这些股票的日线数据，保存到`sample`目录。

## 使用方法

### 1. 快速测试（5只股票，5个交易日）
```bash
python3 collect_large_cap_to_sample.py --n 5 --limit 5
```

### 2. 常用模式（50只股票，120个交易日）
```bash
python3 collect_large_cap_to_sample.py --n 120 --limit 50
```

### 3. 完整模式（所有大市值股票，120个交易日）
```bash
python3 collect_large_cap_to_sample.py --n 120 --limit 0
```
注意：这可能需要1-2小时，处理300-500只股票。

### 4. 自定义参数
```bash
# 收集30只股票的60个交易日数据，市值门槛200亿元
python3 collect_large_cap_to_sample.py --n 60 --limit 30 --min-cap 200

# 指定输出目录
python3 collect_large_cap_to_sample.py --dir my_sample --n 120 --limit 20
```

## 参数说明
- `--n`: 交易日数量（默认120）
- `--min-cap`: 最小流通市值，单位亿元（默认100）
- `--limit`: 限制股票数量，0表示无限制（默认50）
- `--dir`: 数据目录（默认sample）

## 输出文件

### 数据文件
```
sample/
├── 000001.SZ_平安银行_daily_120d_latest.csv
├── 600036.SH_招商银行_daily_120d_latest.csv
├── ...
├── config.json          # 股票配置
└── summary.json         # 收集汇总
```

### 文件格式
- CSV文件：包含指定数量的交易日数据
- 每文件：表头 + n行数据（n为交易日数）
- 数据列：日期、开盘、收盘、最高、最低、成交量、成交额等

## 示例

### 测试运行
```bash
# 清理旧数据
rm -rf sample/

# 运行测试
python3 collect_large_cap_to_sample.py --n 5 --limit 3

# 检查结果
ls -la sample/*.csv
head -3 sample/*5d_latest.csv
```

### 查看汇总信息
```bash
# 查看汇总
cat sample/summary.json | python3 -m json.tool

# 查看配置
cat sample/config.json | python3 -m json.tool
```

## 注意事项
1. 需要网络连接访问akshare API
2. 请求间隔1秒/股票，避免API限制
3. 完整模式需要较长时间（1-2小时）
4. 数据保存在`sample/`目录，可自定义目录名

## 文件说明
- `collect_large_cap_to_sample.py` - 主脚本
- `stock_data_collector.py` - 基础数据收集器
- `sample/` - 数据输出目录# alchemist
