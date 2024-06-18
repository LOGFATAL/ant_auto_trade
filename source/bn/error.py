
from common import logger
from common import Singleton
from binance.error import ClientError, ServerError


class ErrorHandler(metaclass=Singleton):
    
    def __init__(self, app) -> None:
        from ..app.app import AntAutoTrade
        self.app: AntAutoTrade = app
        
        
    def Handle(self, func_name, err, **kwargs) -> None:
        if err is None: return
        
        if isinstance(err, ClientError):
            logger.error(f'{func_name}: ClientError {err.status_code}, ecode: {err.error_code}, emsg: {err.error_message}')
            res = self.HandleClientError(err, **kwargs)
        elif isinstance(err, ServerError):
            logger.error(f'{func_name}: ServerError {err.status_code}, eargs: {err.args}, emsg: {err.message}')
            res = self.HandleServerError(err, **kwargs)
        else:
            logger.error(f'{func_name}: OtherError {err}')
            res = self.HandleOtherError(err, **kwargs)
            
        if res: return
        self.app.pushplat.PushErrorMessage(self.app.trader, err)


    def HandleClientError(self, e: ClientError, **kwargs) -> bool:
        if e.error_code == -2021:
            self.app.trader.ReverseOpenOrder(**kwargs)
            return True
        else:
            logger.error(f'Unhandled error: {e.error_code}, {e.error_message}')
            return False
    
    
    def HandleServerError(self, e: ServerError, **kwargs) -> bool:
        return False
    
        
    def HandleOtherError(self, e, **kwargs) -> bool:
        return False
    