import os
from dotenv import load_dotenv
from setproctitle import setproctitle

from app import report

load_dotenv()
setproctitle(os.getenv("APP_NAME") + '.report')

if __name__ == '__main__':
    app = report.Report()
    app.Run()