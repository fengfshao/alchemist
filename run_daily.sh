#!/bin/bash
# 手动运行日线数据收集

cd $(dirname "$0")
echo "运行日线数据收集..."
python3 run_collector.py --mode daily
echo "完成!"
