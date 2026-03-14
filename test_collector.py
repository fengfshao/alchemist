#!/usr/bin/env python3
"""
测试股票数据收集器
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_data_collector import StockDataCollector
import json


def test_config():
    """测试配置文件加载"""
    print("测试配置文件加载...")
    try:
        with open('stocks_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        print(f"✓ 配置文件加载成功")
        print(f"  股票数量: {len(config['stocks'])}")
        print(f"  数据目录: {config['data_directories']}")
        return True
    except Exception as e:
        print(f"✗ 配置文件加载失败: {e}")
        return False


def test_directories():
    """测试目录创建"""
    print("\n测试目录创建...")
    try:
        collector = StockDataCollector()
        daily_dir = collector.config['data_directories']['daily']
        minute_dir = collector.config['data_directories']['minute']
        
        if os.path.exists(daily_dir) and os.path.exists(minute_dir):
            print(f"✓ 数据目录创建成功")
            print(f"  日线目录: {daily_dir}")
            print(f"  分钟目录: {minute_dir}")
            return True
        else:
            print(f"✗ 数据目录创建失败")
            return False
    except Exception as e:
        print(f"✗ 目录创建测试失败: {e}")
        return False


def test_single_stock():
    """测试单只股票数据获取"""
    print("\n测试单只股票数据获取...")
    try:
        collector = StockDataCollector()
        
        # 测试第一只股票
        if collector.config['stocks']:
            stock = collector.config['stocks'][0]
            print(f"测试股票: {stock['name']}({stock['symbol']})")
            
            # 测试日线数据
            print("  获取日线数据...")
            daily_df = collector.get_daily_data(stock, start_date="20240101", end_date="20240110")
            if daily_df is not None and not daily_df.empty:
                print(f"  ✓ 日线数据获取成功: {len(daily_df)} 条记录")
                print(f"    列名: {list(daily_df.columns)}")
                
                # 保存测试数据
                collector.save_daily_data(daily_df, stock)
            else:
                print("  ✗ 日线数据获取失败")
                return False
            
            # 测试分钟数据
            print("  获取分钟数据...")
            minute_df = collector.get_minute_data(stock, period="1")
            if minute_df is not None and not minute_df.empty:
                print(f"  ✓ 分钟数据获取成功: {len(minute_df)} 条记录")
                print(f"    列名: {list(minute_df.columns)}")
                
                # 保存测试数据
                collector.save_minute_data(minute_df, stock, "1")
            else:
                print("  ✗ 分钟数据获取失败")
                return False
            
            return True
        else:
            print("  ✗ 配置文件中没有股票")
            return False
            
    except Exception as e:
        print(f"  ✗ 股票数据获取测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_data_files():
    """测试生成的数据文件"""
    print("\n测试生成的数据文件...")
    try:
        collector = StockDataCollector()
        daily_dir = collector.config['data_directories']['daily']
        minute_dir = collector.config['data_directories']['minute']
        
        daily_files = [f for f in os.listdir(daily_dir) if f.endswith('.csv')]
        minute_files = [f for f in os.listdir(minute_dir) if f.endswith('.csv')]
        
        print(f"日线数据文件: {len(daily_files)} 个")
        for f in daily_files[:3]:  # 显示前3个文件
            print(f"  - {f}")
        if len(daily_files) > 3:
            print(f"  ... 还有 {len(daily_files) - 3} 个文件")
        
        print(f"分钟数据文件: {len(minute_files)} 个")
        for f in minute_files[:3]:  # 显示前3个文件
            print(f"  - {f}")
        if len(minute_files) > 3:
            print(f"  ... 还有 {len(minute_files) - 3} 个文件")
        
        return len(daily_files) > 0 and len(minute_files) > 0
        
    except Exception as e:
        print(f"✗ 数据文件测试失败: {e}")
        return False


def main():
    """运行所有测试"""
    print("=" * 50)
    print("股票数据收集器测试")
    print("=" * 50)
    
    tests = [
        ("配置文件", test_config),
        ("目录创建", test_directories),
        ("单股票数据", test_single_stock),
        ("数据文件", test_data_files),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"{test_name}测试异常: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    
    all_passed = True
    for test_name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{test_name:15} {status}")
        if not success:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("所有测试通过！系统可以正常使用。")
    else:
        print("部分测试失败，请检查错误信息。")
    print("=" * 50)


if __name__ == "__main__":
    main()