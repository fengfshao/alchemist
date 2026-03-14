#!/bin/bash
# 股票数据收集器定时任务设置脚本

echo "股票数据收集器定时任务设置"
echo "=========================="

# 获取当前目录
CURRENT_DIR=$(pwd)
echo "当前目录: $CURRENT_DIR"

# 检查Python路径
PYTHON_PATH=$(which python3)
if [ -z "$PYTHON_PATH" ]; then
    PYTHON_PATH=$(which python)
fi
echo "Python路径: $PYTHON_PATH"

# 创建crontab配置
echo ""
echo "创建crontab配置..."
echo ""
echo "请将以下内容添加到crontab中 (运行: crontab -e):"
echo ""
echo "# 股票数据收集器定时任务"
echo "# 每天18:00更新日线数据"
echo "0 18 * * * cd $CURRENT_DIR && $PYTHON_PATH run_collector.py --mode update >> $CURRENT_DIR/cron.log 2>&1"
echo ""
echo "# 交易时间每分钟收集1分钟数据 (周一至周五 9:30-15:00)"
echo "# 注意: 分钟数据函数可能需要调整，当前版本主要支持日线数据"
echo "# */1 9-14 * * 1-5 cd $CURRENT_DIR && $PYTHON_PATH run_collector.py --mode minute --period 1 >> $CURRENT_DIR/cron.log 2>&1"
echo ""
echo "# 每周一18:30运行完整数据收集"
echo "30 18 * * 1 cd $CURRENT_DIR && $PYTHON_PATH run_collector.py >> $CURRENT_DIR/cron.log 2>&1"

# 创建systemd服务文件示例
echo ""
echo "=== systemd服务配置示例 ==="
echo ""
echo "创建服务文件: /etc/systemd/system/stock-collector.service"
echo ""
cat << EOF
[Unit]
Description=Stock Data Collector
After=network.target

[Service]
Type=oneshot
User=$(whoami)
WorkingDirectory=$CURRENT_DIR
ExecStart=$PYTHON_PATH run_collector.py --mode update
StandardOutput=append:$CURRENT_DIR/systemd.log
StandardError=append:$CURRENT_DIR/systemd.log

[Install]
WantedBy=multi-user.target
EOF

echo ""
echo "创建定时器文件: /etc/systemd/system/stock-collector.timer"
echo ""
cat << EOF
[Unit]
Description=Run stock collector daily at 18:00

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
EOF

echo ""
echo "启用systemd定时器:"
echo "sudo systemctl enable stock-collector.timer"
echo "sudo systemctl start stock-collector.timer"
echo ""
echo "检查定时器状态:"
echo "systemctl list-timers --all"

# 创建手动运行脚本
echo ""
echo "=== 手动运行脚本 ==="
cat > run_daily.sh << 'SCRIPT'
#!/bin/bash
# 手动运行日线数据收集

cd $(dirname "$0")
echo "运行日线数据收集..."
python3 run_collector.py --mode daily
echo "完成!"
SCRIPT

chmod +x run_daily.sh
echo "已创建 run_daily.sh"

cat > run_update.sh << 'SCRIPT'
#!/bin/bash
# 手动更新最新数据

cd $(dirname "$0")
echo "更新最新日线数据..."
python3 run_collector.py --mode update
echo "完成!"
SCRIPT

chmod +x run_update.sh
echo "已创建 run_update.sh"

echo ""
echo "设置完成!"
echo "可以使用以下命令手动运行:"
echo "  ./run_daily.sh    # 收集日线数据"
echo "  ./run_update.sh   # 更新最新数据"