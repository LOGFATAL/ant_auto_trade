import os
from binance.um_futures import UMFutures
from binance.error import ClientError, ServerError

from common import logger
from account import User

def ExpectHandler(fun_name, error) -> None:
    if isinstance(error, ClientError):
        logger.error(f'Client Error {error.status_code}, ecode: {error.error_code}, emsg: {error.error_message}')
    elif isinstance(error, ServerError):
        logger.error(f'Server Error {error}')
    else:
        logger.error(f'Other Error {error}')

class Client:

    def __init__(self, user: User):
        kwargs: dict = {}
        if os.getenv("TEST_MODE"):
            kwargs["base_url"] = os.getenv("TEST_URL")

        self.client = UMFutures(user.api_key, user.api_secret, kwargs)

    def GetUserData(self) -> dict:
        try:
            res = self.client.balance()
        except ClientError as e:
            logger.error(f'GetUserData Failed!! {e.status_code}, ecode: {e.error_code}, emsg: {e.error_message}')
            return {}
        except ServerError as e:
            logger.error(f'Server Error {e}')
            return {}
        except Exception as e:
            logger.error(f'Other Error {e}')
            return {}

    def GetKlines(self, symbol: str, **kwargs) -> list:
        try:
            res = self.client.klines(symbol, kwargs['interval'], startTime=kwargs['stime'], endTime=kwargs['etime'])
        except ClientError as e:
            logger.error(f'GetKlines Failed!! {e.status_code}, symbol:{symbol}, ecode: {e.error_code}, emsg: {e.error_message}')
            return []
        except ServerError as e:
            logger.error(f'Server Error {e}')
            return []
        except Exception as e:
            logger.error(f'Other Error {e}')
            return []

        if len(res) == 0: return []

        res_list = [k[:8] for k in res]
        for i in range(len(res_list)):
            res_list[i] = [val if isinstance(val, int) else float(val) for val in res_list[i]]

        return res_list


if __name__ == '__main__':
    exch = Binance()
