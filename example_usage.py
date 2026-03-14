#!/usr/bin/env python3
"""
示例：如何使用更新后的股票数据收集器
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_data_collector import StockDataCollector
import pandas as pd

def example_get_daily_data():
    """示例：获取日线数据"""
    print("示例1：获取单只股票的日线数据")
    print("-" * 50)
    
    collector = StockDataCollector()
    
    # 定义股票信息
    stock = {
        "symbol": "000001",
        "name": "平安银行",
        "exchange": "SZ"
    }
    
    # 获取最近5天的数据
    df = collector.get_daily_data(stock, start_date="20260301", end_date="20260305")
    
    if df is not None:
        print(f"获取到 {len(df)} 条记录")
        print(f"数据列: {df.columns.tolist()}")
        print("\n数据预览:")
        print(df.head())
        
        # 验证不包含股票信息
        stock_info_columns = ['股票代码', '股票名称', '交易所']
        has_stock_info = any(col in df.columns for col in stock_info_columns)
        
        if not has_stock_info:
            print("\n✅ 验证通过：数据中不包含股票代码、名称、交易所等信息")
        else:
            print(f"\n❌ 验证失败：数据中包含股票信息列: {[col for col in stock_info_columns if col in df.columns]}")
    
    print("\n" + "=" * 50)

def example_save_daily_data():
    """示例：保存日线数据"""
    print("示例2：保存日线数据到文件")
    print("-" * 50)
    
    collector = StockDataCollector()
    
    # 定义股票信息
    stock = {
        "symbol": "600036",
        "name": "招商银行",
        "exchange": "SH"
    }
    
    # 获取最近3天的数据
    df = collector.get_daily_data(stock, start_date="20260301", end_date="20260303")
    
    if df is not None:
        # 保存数据
        collector.save_daily_data(df, stock)
        
        # 读取保存的文件验证
        daily_dir = collector.config['data_directories']['daily']
        filename = f"{stock['symbol']}_{stock['name']}_daily_latest.csv"
        filepath = os.path.join(daily_dir, filename)
        
        if os.path.exists(filepath):
            saved_df = pd.read_csv(filepath)
            print(f"文件已保存: {filepath}")
            print(f"保存的数据列: {saved_df.columns.tolist()}")
            
            # 验证不包含股票信息
            stock_info_columns = ['股票代码', '股票名称', '交易所']
            has_stock_info = any(col in saved_df.columns for col in stock_info_columns)
            
            if not has_stock_info:
                print("\n✅ 验证通过：保存的文件中不包含股票代码、名称、交易所等信息")
            else:
                print(f"\n❌ 验证失败：保存的文件中包含股票信息列")
    
    print("\n" + "=" * 50)

def example_batch_collect():
    """示例：批量收集数据"""
    print("示例3：批量收集多只股票的日线数据")
    print("-" * 50)
    
    collector = StockDataCollector()
    
    # 从配置文件获取股票列表
    stocks = collector.config['stocks']
    
    print(f"将收集 {len(stocks)} 只股票的日线数据")
    
    for stock in stocks:
        print(f"\n处理: {stock['name']}({stock['symbol']})")
        
        # 获取最近2天的数据
        df = collector.get_daily_data(stock, start_date="20260304", end_date="20260305")
        
        if df is not None:
            print(f"  获取到 {len(df)} 条记录")
            print(f"  数据列: {df.columns.tolist()}")
            
            # 验证不包含股票信息
            stock_info_columns = ['股票代码', '股票名称', '交易所']
            has_stock_info = any(col in df.columns for col in stock_info_columns)
            
            if not has_stock_info:
                print("  ✅ 格式正确")
            else:
                print(f"  ❌ 格式错误：包含股票信息列")
        else:
            print("  ❌ 获取数据失败")
    
    print("\n" + "=" * 50)

def main():
    """主函数"""
    print("=" * 60)
    print("更新后的股票数据收集器使用示例")
    print("说明：日线数据中不再包含股票代码、名称、交易所等信息")
    print("=" * 60)
    
    example_get_daily_data()
    example_save_daily_data()
    example_batch_collect()
    
    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()