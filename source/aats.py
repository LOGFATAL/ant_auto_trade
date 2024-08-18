import os
from dotenv import load_dotenv
from setproctitle import setproctitle

from app import App

load_dotenv()
setproctitle(os.getenv('APP_NAME'))

if __name__ == '__main__':
    app = App()
    app.Launch()