#!/usr/bin/env python3
"""
简化测试 - 只测试日线数据
"""

import sys
import os
import json
import pandas as pd
import akshare as ak
from datetime import datetime, timedelta

def test_daily_data():
    """测试日线数据获取"""
    print("测试日线数据获取...")
    
    # 加载配置
    with open('stocks_config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 测试第一只股票
    stock = config['stocks'][0]
    symbol = stock['symbol']
    name = stock['name']
    
    print(f"测试股票: {name}({symbol})")
    
    # 获取最近7天的数据
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y%m%d')
    
    print(f"日期范围: {start_date} 到 {end_date}")
    
    try:
        df = ak.stock_zh_a_hist(symbol=symbol, period="daily", 
                               start_date=start_date, end_date=end_date, adjust="qfq")
        
        if df.empty:
            print("✗ 获取的数据为空")
            return False
        
        print(f"✓ 成功获取数据: {len(df)} 条记录")
        print("\n数据预览:")
        print(df.head())
        
        print("\n数据列:")
        print(list(df.columns))
        
        # 保存测试文件
        test_dir = "test_output"
        os.makedirs(test_dir, exist_ok=True)
        
        filename = f"{symbol}_{name}_test.csv"
        filepath = os.path.join(test_dir, filename)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"\n✓ 数据已保存到: {filepath}")
        
        return True
        
    except Exception as e:
        print(f"✗ 获取数据失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multiple_stocks():
    """测试多只股票"""
    print("\n" + "="*50)
    print("测试多只股票...")
    
    with open('stocks_config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    success_count = 0
    fail_count = 0
    
    # 测试前3只股票
    for stock in config['stocks'][:3]:
        symbol = stock['symbol']
        name = stock['name']
        
        try:
            # 获取最近3天数据
            end_date = datetime.now().strftime('%Y%m%d')
            start_date = (datetime.now() - timedelta(days=3)).strftime('%Y%m%d')
            
            df = ak.stock_zh_a_hist(symbol=symbol, period="daily", 
                                   start_date=start_date, end_date=end_date, adjust="qfq")
            
            if not df.empty:
                print(f"✓ {name}({symbol}): {len(df)} 条记录")
                success_count += 1
            else:
                print(f"✗ {name}({symbol}): 数据为空")
                fail_count += 1
                
        except Exception as e:
            print(f"✗ {name}({symbol}): 失败 - {e}")
            fail_count += 1
    
    print(f"\n结果: 成功 {success_count}, 失败 {fail_count}")
    return success_count > 0

def main():
    print("="*50)
    print("股票数据收集器 - 简化测试")
    print("="*50)
    
    # 测试单只股票
    test1 = test_daily_data()
    
    # 测试多只股票
    test2 = test_multiple_stocks()
    
    print("\n" + "="*50)
    print("测试完成!")
    
    if test1 and test2:
        print("✓ 所有测试通过!")
        print("\n下一步:")
        print("1. 运行完整收集: python run_collector.py")
        print("2. 或仅收集日线: python run_collector.py --mode daily")
    else:
        print("✗ 部分测试失败")
    
    print("="*50)

if __name__ == "__main__":
    main()