from dotenv import load_dotenv

from app import report

load_dotenv()

if __name__ == '__main__':
    app = report.Report()
    app.Run()