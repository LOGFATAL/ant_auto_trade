#!/bin/bash

# 检查 aats.py 进程是否正在运行
is_running() {
    pgrep -f "aats.py" > /dev/null
}

# 启动 aats.py 进程
start() {
    if is_running; then
        echo "aats.py is already running."
    else
        echo "Starting aats.py..."
        cd /path/to/your/directory || exit
        nohup python3.9 -u aats.py &
        echo "aats.py started."
    fi
}

# 停止 aats.py 进程
stop() {
    if is_running; then
        echo "Stopping aats.py..."
        pkill -f "aats.py"
        echo "aats.py stopped."
    else
        echo "aats.py is not running."
    fi
}

# 重启 aats.py 进程
restart() {
    echo "Restarting aats.py..."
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

