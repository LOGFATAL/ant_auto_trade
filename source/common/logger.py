import os
import time
import logging
import platform
import datetime
from logging.handlers import TimedRotatingFileHandler

import common.utils as utils


class TimeLoggerRolloverHandler(TimedRotatingFileHandler):
    def __init__(self, filename, encoding):
        super(TimeLoggerRolloverHandler, self).__init__(filename, encoding=encoding, when="H", interval=1, backupCount=24)

    def doRollover(self):
        if self.stream:
            self.stream.close()
            self.stream = None

        currentTime = int(time.time())
        dstNow = time.localtime(currentTime)[-1]
        dfn = f"{utils.GetRootPath()}/log/log_{datetime.datetime.now().strftime('%Y%m%d_%H')}.log"
        self.baseFilename = dfn
        if not self.delay: self.stream = self._open()

        newRolloverAt = self.computeRollover(currentTime)
        while newRolloverAt <= currentTime:
            newRolloverAt = newRolloverAt + self.interval

        if (self.when == 'MIDNIGHT' or self.when.startswith('W')) and not self.utc:
            dstAtRollover = time.localtime(newRolloverAt)[-1]
            if dstNow != dstAtRollover:
                if not dstNow:
                    addend = -3600
                else:
                    addend = 3600
                newRolloverAt += addend
        self.rolloverAt = newRolloverAt


# 创建logger对象
logger = logging.getLogger(__name__)

# 设置日志等级
logger.setLevel(logging.DEBUG)

# 追加写入文件a ，设置utf-8编码防止中文写入乱码
file_path = f"{utils.GetRootPath()}/log"
if not os.path.exists(file_path):
    os.makedirs(file_path)

file_name = f"log_{datetime.datetime.now().strftime('%Y%m%d_%H')}.log"
handler = TimeLoggerRolloverHandler(f'{file_path}/{file_name}', encoding='utf-8')

# 向文件输出的日志级别
handler.setLevel(logging.DEBUG)

# 向文件输出的日志信息格式
formatter = logging.Formatter('%(asctime)s[%(levelname)s]: %(message)s %(filename)s:%(lineno)d')
handler.setFormatter(formatter)

# 加载文件到logger对象中
logger.addHandler(handler)

# if platform.system() == 'Windows':
#     console_handler = logging.StreamHandler()
#     console_handler.setLevel(logging.DEBUG)
#     console_handler.setFormatter(formatter)
#     logger.addHandler(console_handler)

if __name__ == "__main__":
    logger.debug('----调试信息 [debug]------')
    logger.info('[info]')
    logger.warning('警告信息[warning]')
    logger.error('错误信息[error]')
    logger.critical('严重错误信息[crtical]')
