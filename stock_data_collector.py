#!/usr/bin/env python3
"""
股票数据收集器
使用akshare库获取每日和每分钟的股票数据
"""

import json
import os
import time
import logging
from datetime import datetime, timedelta
import pandas as pd
import akshare as ak
from typing import Dict, List, Optional
import traceback

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('stock_collector.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class StockDataCollector:
    def __init__(self, config_path: str = 'stocks_config.json'):
        """
        初始化股票数据收集器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = self.load_config()
        self.setup_directories()
        
    def parse_stock_code(self, code: str) -> Dict[str, str]:
        """
        解析股票代码，只支持新格式：
        "000001.SZ" -> {"symbol": "000001", "exchange": "SZ"}
        
        Args:
            code: 股票代码，必须包含交易所后缀
            
        Returns:
            包含symbol和exchange的字典
            
        Raises:
            ValueError: 如果code格式不正确
        """
        if '.' not in code:
            raise ValueError(f"股票代码格式错误: {code}，必须包含交易所后缀（如 .SZ 或 .SH）")
        
        symbol, exchange = code.split('.', 1)
        if not exchange or exchange not in ['SH', 'SZ']:
            raise ValueError(f"交易所后缀错误: {exchange}，必须是 SH 或 SZ")
        
        return {"symbol": symbol, "exchange": exchange}
        
    def load_config(self) -> Dict:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info(f"成功加载配置文件: {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            raise
    
    def setup_directories(self):
        """创建数据目录"""
        daily_dir = self.config['data_directories']['daily']
        minute_dir = self.config['data_directories']['minute']
        
        os.makedirs(daily_dir, exist_ok=True)
        os.makedirs(minute_dir, exist_ok=True)
        
        logger.info(f"数据目录已创建: {daily_dir}, {minute_dir}")
    
    def get_stock_symbol(self, stock: Dict) -> str:
        """获取完整的股票代码"""
        exchange = stock['exchange']
        symbol = stock['symbol']
        
        if exchange == 'SH':
            return f"sh{symbol}"
        elif exchange == 'SZ':
            return f"sz{symbol}"
        else:
            return symbol
    
    def get_daily_data(self, stock: Dict, start_date: str = None, end_date: str = None, n: int = None) -> Optional[pd.DataFrame]:
        """
        获取每日股票数据
        
        Args:
            stock: 股票配置字典
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
            n: 获取最近n天的数据（优先级高于start_date）
            
        Returns:
            pandas DataFrame 或 None
        """
        try:
            # 解析股票代码 - 只支持新格式
            if 'code' not in stock:
                raise ValueError("股票配置必须包含 'code' 字段，旧格式不再支持")
            
            code_info = self.parse_stock_code(stock['code'])
            symbol = code_info['symbol']
            exchange = code_info['exchange']
            
            stock_name = stock['name']
            
            logger.info(f"获取 {stock_name}({symbol}.{exchange}) 的日线数据...")
            
            # 如果没有指定结束日期，使用今天
            if not end_date:
                end_date = datetime.now().strftime('%Y%m%d')
            
            # 处理日期参数优先级：n > start_date
            if n is not None and n > 0:
                # 使用n参数获取最近n个交易日的数据
                # 为了确保获取到足够的交易日，我们请求更多的自然日
                # 假设一周有5个交易日，一个月有20-22个交易日
                # 所以对于n个交易日，我们请求n * 1.8个自然日（考虑节假日、周末和长假）
                natural_days = int(n * 1.8)
                start_date = (datetime.now() - timedelta(days=natural_days)).strftime('%Y%m%d')
                logger.info(f"使用n参数: 获取最近{n}个交易日数据 (请求{natural_days}个自然日: {start_date} 到 {end_date})")
            elif n is not None and n <= 0:
                # n为0或负数，使用默认
                logger.warning(f"n参数值无效: {n}，使用默认120个交易日")
                natural_days = int(120 * 1.8)  # 120个交易日大约需要216个自然日
                start_date = (datetime.now() - timedelta(days=natural_days)).strftime('%Y%m%d')
                logger.info(f"使用默认: 获取最近120个交易日数据 (请求{natural_days}个自然日: {start_date} 到 {end_date})")
            elif not start_date:
                # 默认获取最近120个交易日数据
                natural_days = int(120 * 1.8)  # 120个交易日大约需要216个自然日
                start_date = (datetime.now() - timedelta(days=natural_days)).strftime('%Y%m%d')
                logger.info(f"使用默认: 获取最近120个交易日数据 (请求{natural_days}个自然日: {start_date} 到 {end_date})")
            else:
                logger.info(f"使用指定日期: {start_date} 到 {end_date}")
            
            # 使用akshare获取日线数据 - 注意：symbol参数只需要股票代码，不需要交易所前缀
            df = ak.stock_zh_a_hist(symbol=symbol, period="daily", 
                                   start_date=start_date, end_date=end_date, adjust="qfq")
            
            if df.empty:
                logger.warning(f"未获取到 {stock_name}({symbol}.{exchange}) 的日线数据")
                return None
            
            # 根据要求，移除股票代码列（如果存在）
            columns_to_remove = ['股票代码']
            existing_columns = [col for col in columns_to_remove if col in df.columns]
            
            if existing_columns:
                df = df.drop(columns=existing_columns)
                logger.info(f"已移除列: {existing_columns}")
            
            logger.info(f"成功获取 {stock_name}({symbol}.{exchange}) 的日线数据，共 {len(df)} 条记录")
            return df
            
        except Exception as e:
            logger.error(f"获取 {stock.get('name', '未知')} 日线数据失败: {e}")
            logger.error(traceback.format_exc())
            return None
    
    def get_minute_data(self, stock: Dict, period: str = "1") -> Optional[pd.DataFrame]:
        """
        获取分钟级股票数据
        
        Args:
            stock: 股票配置字典
            period: 分钟周期 (1, 5, 15, 30, 60)
            
        Returns:
            pandas DataFrame 或 None
        """
        try:
            # 解析股票代码 - 只支持新格式
            if 'code' not in stock:
                raise ValueError("股票配置必须包含 'code' 字段，旧格式不再支持")
            
            code_info = self.parse_stock_code(stock['code'])
            symbol = code_info['symbol']
            exchange = code_info['exchange']
            
            stock_name = stock['name']
            
            logger.info(f"获取 {stock_name}({symbol}.{exchange}) 的 {period}分钟数据...")
            
            # 使用akshare获取分钟数据
            # 注意：akshare的分钟数据函数可能需要不同的参数格式
            try:
                # 尝试第一种方法
                df = ak.stock_zh_a_hist_min_em(symbol=symbol, period=period, 
                                              start_date="", end_date="", adjust="")
            except:
                # 如果失败，尝试其他方法
                logger.warning(f"第一种方法失败，尝试其他方法获取分钟数据")
                # 这里可以添加其他获取分钟数据的方法
                return None
            
            if df.empty:
                logger.warning(f"未获取到 {stock_name}({symbol}) 的 {period}分钟数据")
                return None
            
            # 根据要求，移除股票代码列（如果存在）
            columns_to_remove = ['股票代码']
            existing_columns = [col for col in columns_to_remove if col in df.columns]
            
            if existing_columns:
                df = df.drop(columns=existing_columns)
                logger.info(f"已移除列: {existing_columns}")
            
            logger.info(f"成功获取 {stock_name}({symbol}) 的 {period}分钟数据，共 {len(df)} 条记录")
            return df
            
        except Exception as e:
            logger.error(f"获取 {stock.get('name', '未知')} {period}分钟数据失败: {e}")
            logger.error(traceback.format_exc())
            return None
    
    def save_daily_data(self, df: pd.DataFrame, stock: Dict, n: int = None):
        """保存日线数据到CSV文件，支持自动合并和固定窗口
        
        Args:
            df: 新的日线数据
            stock: 股票配置
            n: 窗口大小（天数），如果为None则使用默认值
        """
        try:
            daily_dir = self.config['data_directories']['daily']
            stock_name = stock['name']
            
            # 获取股票代码 - 只支持新格式
            if 'code' not in stock:
                raise ValueError("股票配置必须包含 'code' 字段，旧格式不再支持")
            
            code = stock['code']
            
            # 确定窗口大小
            if n is None:
                # 如果没有指定n，使用默认值（现在是120天）
                n = 120
            
            # 生成带窗口大小的最新数据文件名
            latest_file = os.path.join(daily_dir, f"{code}_{stock_name}_daily_{n}d_latest.csv")
            
            # 检查是否已存在最新数据文件
            if os.path.exists(latest_file):
                # 读取现有数据
                existing_df = pd.read_csv(latest_file)
                
                # 检查日期列名（可能是'date'或'日期'）
                date_column = 'date' if 'date' in df.columns else '日期'
                
                # 确保现有数据也有相同的列名
                if date_column not in existing_df.columns and '日期' in existing_df.columns:
                    existing_df = existing_df.rename(columns={'日期': 'date'})
                    date_column = 'date'
                
                # 合并新旧数据，按日期去重（保留最新的）
                combined_df = pd.concat([existing_df, df])
                combined_df[date_column] = pd.to_datetime(combined_df[date_column])
                combined_df = combined_df.drop_duplicates(subset=[date_column], keep='last')
                combined_df = combined_df.sort_values(date_column, ascending=False)
                
                # 如果数据行数超过窗口大小，只保留最新的n行
                if len(combined_df) > n:
                    combined_df = combined_df.head(n)
                
                # 重新排序为升序
                combined_df = combined_df.sort_values(date_column, ascending=True)
                
                logger.info(f"合并数据: 原有 {len(existing_df)} 行，新增 {len(df)} 行，合并后 {len(combined_df)} 行")
            else:
                # 如果没有现有数据，直接使用新数据
                # 检查日期列名
                date_column = 'date' if 'date' in df.columns else '日期'
                combined_df = df.sort_values(date_column, ascending=True)
                logger.info(f"创建新文件: {len(combined_df)} 行数据")
            
            # 按日期降序排列，然后取最新的n行
            combined_df = combined_df.sort_values(date_column, ascending=False)
            if len(combined_df) > n:
                combined_df = combined_df.head(n)
            combined_df = combined_df.sort_values(date_column, ascending=True)  # 恢复升序
            
            # 保存数据到CSV文件
            combined_df.to_csv(latest_file, index=False, encoding='utf-8-sig')
            
            # 检查数据行数是否达到预期
            if len(combined_df) < n:
                logger.warning(f"数据不足: 期望{n}个交易日，实际获取{len(combined_df)}个交易日。文件: {latest_file}")
            else:
                logger.info(f"数据保存完成: {len(combined_df)} 行数据已保存到 {latest_file} (窗口大小: {n}个交易日)")
            
        except Exception as e:
            logger.error(f"保存日线数据失败: {e}")
    
    def save_minute_data(self, df: pd.DataFrame, stock: Dict, period: str, n: int = None):
        """保存分钟数据到CSV文件
        
        Args:
            df: 新的分钟数据
            stock: 股票配置
            period: 分钟周期
            n: 窗口大小（天数），如果为None则不限制
        """
        try:
            minute_dir = self.config['data_directories']['minute']
            stock_name = stock['name']
            
            # 获取股票代码 - 只支持新格式
            if 'code' not in stock:
                raise ValueError("股票配置必须包含 'code' 字段，旧格式不再支持")
            
            code = stock['code']
            
            # 生成带日期的文件名
            date_str = datetime.now().strftime('%Y%m%d_%H%M')
            filename = f"{code}_{stock_name}_{period}min_{date_str}.csv"
            filepath = os.path.join(minute_dir, filename)
            
            # 保存带日期的数据文件
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.info(f"分钟数据已保存: {filepath}")
            
            # 生成最新数据文件名
            if n is not None:
                latest_file = os.path.join(minute_dir, f"{code}_{stock_name}_{period}min_{n}d_latest.csv")
            else:
                latest_file = os.path.join(minute_dir, f"{code}_{stock_name}_{period}min_latest.csv")
            
            # 检查是否已存在最新数据文件
            if os.path.exists(latest_file):
                # 读取现有数据
                existing_df = pd.read_csv(latest_file)
                
                # 合并新旧数据，按时间戳去重（保留最新的）
                combined_df = pd.concat([existing_df, df])
                # 假设时间戳列名为'time'或'datetime'
                time_col = 'time' if 'time' in combined_df.columns else 'datetime'
                combined_df[time_col] = pd.to_datetime(combined_df[time_col])
                combined_df = combined_df.drop_duplicates(subset=[time_col], keep='last')
                combined_df = combined_df.sort_values(time_col, ascending=False)
                
                # 如果指定了窗口大小n，按天数过滤
                if n is not None:
                    # 计算n天前的时间
                    cutoff_date = datetime.now() - timedelta(days=n)
                    combined_df = combined_df[combined_df[time_col] >= cutoff_date]
                
                # 重新排序为升序
                combined_df = combined_df.sort_values(time_col, ascending=True)
                
                logger.info(f"合并分钟数据: 原有 {len(existing_df)} 行，新增 {len(df)} 行，合并后 {len(combined_df)} 行")
            else:
                # 如果没有现有数据，直接使用新数据
                combined_df = df
                logger.info(f"创建新分钟数据文件: {len(combined_df)} 行数据")
            
            # 保存合并后的数据
            combined_df.to_csv(latest_file, index=False, encoding='utf-8-sig')
            if n is not None:
                logger.info(f"最新分钟数据已保存: {latest_file} (窗口大小: {n}天)")
            else:
                logger.info(f"最新分钟数据已保存: {latest_file}")
            
        except Exception as e:
            logger.error(f"保存分钟数据失败: {e}")
    
    def collect_all_daily_data(self, start_date: str = None, end_date: str = None, n: int = None):
        """收集所有股票的日线数据"""
        logger.info("开始收集所有股票的日线数据...")
        
        success_count = 0
        fail_count = 0
        
        for stock in self.config['stocks']:
            df = self.get_daily_data(stock, start_date, end_date, n)
            if df is not None:
                self.save_daily_data(df, stock, n)
                success_count += 1
            else:
                fail_count += 1
            
            # 避免请求过于频繁
            time.sleep(1)
        
        logger.info(f"日线数据收集完成: 成功 {success_count}, 失败 {fail_count}")
    
    def collect_all_minute_data(self, period: str = "1", n: int = None):
        """收集所有股票的分钟数据
        
        Args:
            period: 分钟周期 (1, 5, 15, 30, 60)
            n: 窗口大小（天数），如果为None则不限制
        """
        logger.info(f"开始收集所有股票的 {period}分钟数据...")
        
        success_count = 0
        fail_count = 0
        
        for stock in self.config['stocks']:
            df = self.get_minute_data(stock, period)
            if df is not None:
                self.save_minute_data(df, stock, period, n)
                success_count += 1
            else:
                fail_count += 1
            
            # 避免请求过于频繁
            time.sleep(1)
        
        logger.info(f"{period}分钟数据收集完成: 成功 {success_count}, 失败 {fail_count}")
    
    def update_daily_data(self, n: int = None):
        """更新日线数据（获取最新一天的数据）"""
        logger.info("开始更新日线数据...")
        
        today = datetime.now().strftime('%Y%m%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
        
        self.collect_all_daily_data(start_date=yesterday, end_date=today, n=n)
    
    def run_once(self, n: int = None):
        """运行一次完整的数据收集
        
        Args:
            n: 获取最近n天的数据
        """
        logger.info("=" * 50)
        logger.info("开始运行股票数据收集器")
        logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 50)
        
        # 收集日线数据
        self.collect_all_daily_data(n=n)
        
        # 收集分钟数据（1分钟和5分钟）
        self.collect_all_minute_data(period="1")
        self.collect_all_minute_data(period="5")
        
        logger.info("=" * 50)
        logger.info("股票数据收集完成")
        logger.info("=" * 50)


def main():
    """主函数"""
    try:
        collector = StockDataCollector()
        
        # 运行一次完整收集
        collector.run_once()
        
        # 或者只更新最新数据
        # collector.update_daily_data()
        
    except Exception as e:
        logger.error(f"程序运行失败: {e}")
        logger.error(traceback.format_exc())


if __name__ == "__main__":
    main()