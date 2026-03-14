#!/bin/bash
# 手动更新最新数据

cd $(dirname "$0")
echo "更新最新日线数据..."
python3 run_collector.py --mode update
echo "完成!"
