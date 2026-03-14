# 获取A股流通市值大于100亿的股票代码

## 脚本说明

### 1. 最简版本 (`codes_only.py`)
只输出股票代码，一行一个：
```bash
python3 codes_only.py
```

输出示例：
```
000001.SZ
600036.SH
601318.SH
600519.SH
...
```

### 2. 使用示例

```bash
# 运行脚本
cd stocks
python3 codes_only.py

# 保存到文件
python3 codes_only.py > large_cap_codes.txt

# 统计数量
python3 codes_only.py | wc -l

# 查看前10个
python3 codes_only.py | head -10

# 查看后10个
python3 codes_only.py | tail -10
```

### 3. 脚本内容

`codes_only.py`:
```python
#!/usr/bin/env python3
"""
最简版本：只输出股票代码，一行一个
"""
import akshare as ak
import pandas as pd

def main():
    # 获取数据
    df = ak.stock_zh_a_spot_em()
    
    # 筛选流通市值大于100亿
    df['流通市值_数值'] = pd.to_numeric(df['流通市值'], errors='coerce')
    df['流通市值_亿元'] = df['流通市值_数值'] / 1e8
    large_cap = df[df['流通市值_亿元'] > 100].copy()
    
    # 输出代码，一行一个
    for _, row in large_cap.iterrows():
        code = str(row['代码']).strip().zfill(6)
        
        if code.startswith('6'):
            code_with_suffix = f"{code}.SH"
        elif code.startswith('0') or code.startswith('3'):
            code_with_suffix = f"{code}.SZ"
        elif code.startswith('4') or code.startswith('8'):
            code_with_suffix = f"{code}.BJ"
        else:
            continue
        
        print(code_with_suffix)
    
    # 输出统计信息到stderr
    import sys
    sys.stderr.write(f"\n总计: {len(large_cap)} 只流通市值大于100亿的股票\n")

if __name__ == '__main__':
    main()
```

## 功能说明

1. **数据来源**: 使用akshare获取A股实时行情数据
2. **筛选条件**: 流通市值大于100亿元人民币
3. **代码格式**: 标准化为6位代码 + 交易所后缀
   - `.SH`: 上交所（代码以6开头）
   - `.SZ`: 深交所（代码以0或3开头）
   - `.BJ`: 北交所（代码以4或8开头）
4. **输出格式**: 每行一个股票代码，可直接用于其他脚本

## 依赖要求

```bash
pip install akshare pandas
```

## 扩展使用

### 与其他脚本配合
```bash
# 获取代码并传递给数据收集脚本
python3 codes_only.py | head -20 | while read code; do
    echo "处理 $code"
    # 调用其他脚本处理
done
```

### 修改筛选条件
如需修改市值阈值，修改第14行：
```python
large_cap = df[df['流通市值_亿元'] > 100].copy()  # 改为其他数值
```

### 添加其他输出
如需同时输出股票名称：
```python
print(f"{code_with_suffix} {row['名称']}")
```

## 注意事项

1. 需要网络连接访问akshare API
2. 流通市值单位：akshare返回的是"元"，脚本中转换为"亿元"
3. 只包含A股股票，不包括B股、港股等
4. 实时数据，每次运行结果可能略有不同