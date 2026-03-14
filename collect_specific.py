#!/usr/bin/env python3
"""
收集指定天数的股票数据
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
import json
import akshare as ak
import pandas as pd
import argparse


def collect_stock_data(symbol, days, stock_name=None, exchange=None):
    """
    收集指定股票指定天数的日线数据
    
    Args:
        symbol: 股票代码
        days: 天数
        stock_name: 股票名称（可选）
        exchange: 交易所（可选）
    
    Returns:
        pandas DataFrame
    """
    # 计算日期
    end_date = datetime.now().strftime('%Y%m%d')
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y%m%d')
    
    print(f"收集 {symbol}{'(' + stock_name + ')' if stock_name else ''} 最近{days}天日线数据")
    print(f"日期范围: {start_date} 到 {end_date}")
    
    # 获取数据
    df = ak.stock_zh_a_hist(symbol=symbol, period='daily', 
                           start_date=start_date, end_date=end_date, adjust='qfq')
    
    if df.empty:
        print(f"警告: 未获取到 {symbol} 的数据")
        return None
    
    # 添加股票信息
    if stock_name:
        df['股票代码'] = symbol
        df['股票名称'] = stock_name
    if exchange:
        df['交易所'] = exchange
    df['数据周期'] = f'{days}天日线'
    
    return df


def save_data(df, symbol, stock_name, days, output_dir='daily_data'):
    """保存数据到文件"""
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成文件名
    date_str = datetime.now().strftime('%Y%m%d')
    filename = f"{symbol}_{stock_name}_{days}d_{date_str}.csv"
    filepath = os.path.join(output_dir, filename)
    
    # 保存数据
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    return filepath


def main():
    parser = argparse.ArgumentParser(description='收集指定天数的股票数据')
    parser.add_argument('symbol', help='股票代码')
    parser.add_argument('days', type=int, help='天数')
    parser.add_argument('--name', help='股票名称（可选）')
    parser.add_argument('--exchange', choices=['SH', 'SZ'], help='交易所（可选）')
    parser.add_argument('--output', default='daily_data', help='输出目录')
    
    args = parser.parse_args()
    
    try:
        # 收集数据
        df = collect_stock_data(args.symbol, args.days, args.name, args.exchange)
        
        if df is None:
            print("数据收集失败")
            sys.exit(1)
        
        print(f"成功获取: {len(df)} 条记录")
        print(f"实际日期范围: {df['日期'].min()} 到 {df['日期'].max()}")
        
        # 计算实际天数
        start_date = datetime.strptime(df['日期'].min(), '%Y-%m-%d')
        end_date = datetime.strptime(df['日期'].max(), '%Y-%m-%d')
        actual_days = (end_date - start_date).days
        print(f"实际交易日数: {actual_days} 天")
        
        # 保存数据
        stock_name = args.name if args.name else args.symbol
        filepath = save_data(df, args.symbol, stock_name, args.days, args.output)
        
        print(f"\n数据已保存到: {filepath}")
        print(f"文件大小: {os.path.getsize(filepath):,} 字节")
        
        # 显示数据统计
        print("\n=== 数据统计 ===")
        print(f"开盘价: {df['开盘'].min():.2f} - {df['开盘'].max():.2f}")
        print(f"收盘价: {df['收盘'].min():.2f} - {df['收盘'].max():.2f}")
        print(f"最高价: {df['最高'].min():.2f} - {df['最高'].max():.2f}")
        print(f"最低价: {df['最低'].min():.2f} - {df['最低'].max():.2f}")
        print(f"平均成交量: {df['成交量'].mean():,.0f}")
        print(f"平均成交额: {df['成交额'].mean():,.0f}")
        print(f"平均涨跌幅: {df['涨跌幅'].mean():.2f}%")
        
        # 显示最新数据
        print("\n=== 最新5个交易日 ===")
        latest = df[['日期', '开盘', '收盘', '最高', '最低', '成交量', '涨跌幅']].tail()
        print(latest.to_string(index=False))
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()