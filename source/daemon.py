import os
from dotenv import load_dotenv
from setproctitle import setproctitle

from app import daemon

load_dotenv()
setproctitle(os.getenv("APP_NAME") + '.daemon')

if __name__ == '__main__':
    app = daemon.Daemon()
    app.Run()