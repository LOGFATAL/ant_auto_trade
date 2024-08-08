#!/bin/bash

# 检查 report.py 进程是否正在运行
is_running() {
    pgrep -f "report.py" > /dev/null
}

# 启动 report.py 进程
start() {
    if is_running; then
        echo "report.py is already running."
    else
        echo "Starting report.py..."
        cd ./source || exit
        nohup python3.9 -u report.py > report.log &
        echo "report.py started."
    fi
}

# 停止 report.py 进程
stop() {
    if is_running; then
        echo "Stopping report.py..."
        pkill -f "report.py"
        echo "report.py stopped."
    else
        echo "report.py is not running."
    fi
}

# 重启 report.py 进程
restart() {
    echo "Restarting report.py..."
    stop
    start
}

# 根据参数执行对应的操作
case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    *)
        echo "Usage: $0 {start|stop|restart}"
        exit 1
        ;;
esac

exit 0

