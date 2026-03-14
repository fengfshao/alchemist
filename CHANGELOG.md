# 股票数据收集器更新日志

## 2026-03-13 - 配置格式更新

### 变更内容

1. **更新了配置文件格式**：
   - 将 `symbol` 和 `exchange` 字段合并为 `code` 字段
   - 新格式：`"code": "000001.SZ"`（包含交易所后缀）
   - 旧格式仍然支持，保持向后兼容

2. **更新了 `stock_data_collector.py` 文件**：
   - 添加了 `parse_stock_code()` 方法，用于解析新的code格式
   - 更新了 `get_daily_data()` 和 `get_minute_data()` 方法，支持新旧两种格式
   - 更新了 `save_daily_data()` 和 `save_minute_data()` 方法，使用code参数生成文件名
   - 所有方法都保持向后兼容

3. **执行了配置文件迁移**：
   - 运行了 `migrate_config.py` 脚本
   - 自动备份了原配置文件为 `stocks_config.json.backup`
   - 将10只股票的配置从旧格式迁移到新格式

### 新的配置格式示例

```json
{
  "stocks": [
    {
      "code": "000001.SZ",
      "name": "平安银行"
    },
    {
      "code": "600036.SH",
      "name": "招商银行"
    }
  ]
}
```

### 向后兼容性

代码同时支持新旧两种格式：

**新格式（推荐）：**
```python
stock = {
    "code": "000001.SZ",
    "name": "平安银行"
}
```

**旧格式（仍然支持）：**
```python
stock = {
    "symbol": "000001",
    "name": "平安银行",
    "exchange": "SZ"
}
```

### 文件命名变化

使用新格式后，生成的文件名将包含完整的code信息：
- 旧文件名：`000001_平安银行_daily_latest.csv`
- 新文件名：`000001.SZ_平安银行_daily_latest.csv`

### 验证结果

✅ 所有测试通过：
1. 代码解析测试 - 通过
2. 配置格式验证 - 通过
3. 向后兼容性测试 - 通过
4. 文件命名测试 - 通过
5. 数据收集功能测试 - 通过

## 2026-03-13 - 日线数据格式更新

### 变更内容

1. **更新了 `stock_data_collector.py` 文件**：
   - 修改了 `get_daily_data()` 方法，移除akshare返回的"股票代码"列
   - 修改了 `get_minute_data()` 方法，同样移除"股票代码"列（如果存在）
   - 不再添加额外的股票信息列（股票代码、股票名称、交易所）

2. **清理了旧的数据文件**：
   - 运行了 `cleanup_old_data.py` 脚本
   - 清理了18个日线数据文件，移除了股票信息列
   - 分钟数据文件无需清理（无文件存在）

### 更新后的数据格式

**日线数据列（11列）：**
- 日期
- 开盘
- 收盘
- 最高
- 最低
- 成交量
- 成交额
- 振幅
- 涨跌幅
- 涨跌额
- 换手率

**已移除的列：**
- 股票代码
- 股票名称
- 交易所

### 使用示例

```python
from stock_data_collector import StockDataCollector

collector = StockDataCollector()

# 使用新格式
stock = {
    "code": "000001.SZ",
    "name": "平安银行"
}

# 获取日线数据（不包含股票信息）
df = collector.get_daily_data(stock, start_date="20260301", end_date="20260305")

# 保存数据（文件将不包含股票信息）
collector.save_daily_data(df, stock)
```

### 注意事项

1. 新生成的数据文件将不再包含股票代码、名称、交易所等信息
2. 配置文件已迁移到新的code格式，旧格式仍然支持
3. 如果需要关联股票信息，需要在外部维护映射关系
4. 备份文件位于 `stocks_config.json.backup`