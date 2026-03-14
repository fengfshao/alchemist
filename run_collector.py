#!/usr/bin/env python3
"""
快速运行股票数据收集器
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_data_collector import StockDataCollector
import argparse


def main():
    parser = argparse.ArgumentParser(description='股票数据收集器')
    parser.add_argument('--mode', choices=['all', 'daily', 'minute', 'update'], 
                       default='all', help='运行模式: all(全部), daily(仅日线), minute(仅分钟), update(更新日线)')
    parser.add_argument('--period', default='1', help='分钟周期 (1, 5, 15, 30, 60)')
    parser.add_argument('--start', help='开始日期 (YYYYMMDD)')
    parser.add_argument('--end', help='结束日期 (YYYYMMDD)')
    parser.add_argument('--n', type=int, help='获取最近n天的数据')
    
    args = parser.parse_args()
    
    try:
        collector = StockDataCollector()
        
        if args.mode == 'all':
            collector.run_once(n=args.n)
        elif args.mode == 'daily':
            collector.collect_all_daily_data(args.start, args.end, args.n)
        elif args.mode == 'minute':
            collector.collect_all_minute_data(args.period, n=args.n)
        elif args.mode == 'update':
            collector.update_daily_data(n=args.n)
            
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()