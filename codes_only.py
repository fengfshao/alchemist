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