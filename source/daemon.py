from dotenv import load_dotenv

from app import daemon

load_dotenv()

if __name__ == '__main__':
    app = daemon.Daemon()
    app.Run()