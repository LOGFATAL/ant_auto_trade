import os
import enum
import time
import subprocess
from dotenv import load_dotenv
from setproctitle import setproctitle

from pushplat import PlatDingTalk

load_dotenv()
setproctitle(os.getenv("APP_NAME") + '.daemon')

print('--------------', os.getcwd(), '--------------')
@enum.unique
class dae_col(enum.Enum):
    app_name            = '量化程序'
    status              = '进程状态'
    reason              = '提醒原因'
    loop_delay          = '进程延迟'


class Daemon:
    
    def __init__(self) -> None:
        if int(os.getenv("TEST_MODE")): 
            dt_secret = os.getenv('TEST_DT_SECRET')
            dt_webhook = os.getenv('TEST_DT_WEBHOOK')
        else:
            dt_secret = os.getenv('DT_SECRET')
            dt_webhook = os.getenv('DT_WEBHOOK')

        self.app_name = os.getenv("APP_NAME")
        self.pushplat = PlatDingTalk(dt_secret, dt_webhook)


    def Run(self) -> None:
        while True:
            # 替换为你的程序命令
            try:
                # 检查程序是否在运行
                result = subprocess.run(['pgrep', '-f', f'{self.app_name}.main'], stdout=subprocess.PIPE)
                if not result.stdout:
                    self.SendMessage()
            except Exception as e:
                self.SendMessage()
                print(f"Error: {e}")

            time.sleep(30)


    def SendMessage(self) -> None:
        status = '宕机'
        
        report_dict: dict = {}
        report_dict[dae_col.app_name.value]       = self.app_name
        report_dict[dae_col.status.value]         = status
        report_dict[dae_col.reason.value]         = self.GetTraceBack()
        
        self.pushplat.PushDaemonMessage(status, report_dict)


    def GetTraceBack(self) -> str:
        if not os.path.exists('./output.log'):
            return "output.log file not found."
        
        with open('./output.log', 'r') as file:
            lines = file.readlines()
        
        begin_flag = None
        for i, line in enumerate(lines[::-1]):
            if 'Traceback' in line:
                begin_flag = i
                break
        
        if begin_flag is None:
            return "output.log is empty"
        
        begin_flag = abs(begin_flag - len(lines) + 1)
        if begin_flag is not None:
            traceback_content = '|split|'.join(lines[begin_flag:])
            return traceback_content
        else:
            return "No 'Traceback' found in the file."

if __name__ == "__main__":
    app = Daemon()
    app.Run()
