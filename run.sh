#!/bin/bash

# 文件名
ENV_FILE=".env"

# 检查 .env 文件是否存在
if [[ ! -f "$ENV_FILE" ]]; then
  echo "Error: $ENV_FILE does not exist."
  exit 1
fi

# 读取 APP_NAME 的值
APP_NAME=$(grep '^APP_NAME=' "$ENV_FILE" | cut -d '=' -f 2 | tr -d '"')


# 检查 app 进程是否正在运行
is_running() {
    pgrep -f "$APP_NAME" > /dev/null
}

# 启动 app 进程
start() {
    if is_running; then
        echo "$APP_NAME is already running."
    else
        echo "Starting $APP_NAME & daemon..."
        cd ./source || exit
        nohup python3.9 -u $APP_NAME > output.log &
        cd ./app || exit
        python3.9 daemon.py &
        echo "$APP_NAME & daemon started."
    fi
}

# 停止 app 进程
stop() {
    if is_running; then
        echo "Stopping $APP_NAME..."
        pkill -f "$APP_NAME"
        pkill -f "$APP_NAME.daemon"
        echo "$APP_NAME & daemon stopped."
    else
        echo "$APP_NAME & daemon is not running."
    fi
}

# 重启 app 进程
restart() {
    echo "Restarting $APP_NAME & daemon..."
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

