import warnings
import pandas as pd
import pandas_ta as ta

from common.defines import eind

warnings.filterwarnings("ignore")


class IndBase:

    def __init__(self, name: str, args: dict) -> None:
        self.sig: int = 0
        self.name: str = name
        self.args: dict = args
        self.df: pd.DataFrame = pd.DataFrame()

    def Run(self, df_list: list[pd.DataFrame]) -> int:
        sig_list: list = []
        for df in df_list:
            sig_list.append(self.Calc(df.copy()))
        
        sig_count = abs(sum(sig_list))
        if sig_count != len(df_list):
            return 0
        
        return sig_count[0]
    
    def Calc(self, df: pd.DataFrame) -> int:
        self.df = df.reset_index(drop=True)
        self.CalcInd()
        self.CalcSig()
        self.CalcRes()
        
        return self.sig
        
    def CalcTrig(self, param, df: pd.DataFrame) -> pd.DataFrame:
        self.args = param
        self.Calc(df)
        
        res = self.df.loc[self.df['signal'].notnull()]
        return pd.DataFrame({'time': res['time'], 'signal': res['signal']})

    def CalcInd(self) -> None:
        ...
    def CalcSig(self) -> None:
        ...
    def CalcRes(self) -> None:
        
        signal = self.df.iloc[-1]['signal']
        self.sig = 0 if pd.isna(signal) else signal

    def LogInfo(self) -> str:
        ...
    def SaveData(self) -> str:
        ...
    def LoadData(self, content: str) -> None:
        ...


class IndBbands(IndBase):
    """
        计算交易对的Boll指标

        指标运算需要的参数: std, len
    """

    def __init__(self) -> None:
        super().__init__(eind.boll.name)

    def CalcInd(self) -> None:
        df = self.df
        res = ta.bbands(df['close'], self.args['len'], self.args['std'])
        df['lower'] = res[res.columns[0]]
        df['upper'] = res[res.columns[2]]

    def CalcSig(self) -> None:
        df = self.df
        df.loc[df['high'] > df['upper'], 'signal'] = -1
        df.loc[df['low'] < df['lower'], 'signal'] = 1


class IndRsi(IndBase):
    """
        计算交易对的Rsi指标

        指标运算需要的参数: len
    """

    def __init__(self) -> None:
        super().__init__(eind.rsi.name)

    def CalcInd(self) -> None:
        df = self.df
        res = ta.rsi(df['close'], self.args['len'])
        df['rsi'] = res

    def CalcSig(self) -> None:
        df = self.df
        df.loc[df['rsi'] >= self.args['up'], 'signal'] = -1
        df.loc[df['rsi'] <= self.args['low'], 'signal'] = 1


class IndKdj(IndBase):
    """
        计算交易对的Kdj指标

        指标运算需要的参数: std, len, sig, up, low
    """

    def __init__(self) -> None:
        super().__init__(eind.kdj.name)

    def CalcInd(self) -> None:
        df = self.df
        res = ta.kdj(df['high'], df['low'], df['close'], self.args['len'], self.args['sig'])
        df['k'] = res[res.columns[0]]

    def CalcSig(self) -> None:
        df = self.df
        df.loc[df['k'] >= self.args['up'], 'signal'] = -1
        df.loc[df['k'] <= self.args['low'], 'signal'] = 1


class IndTd(IndBase):

    def __init__(self) -> None:
        super().__init__(eind.td.name)

    def CalcInd(self) -> None:
        df = self.df
        res = ta.exhc(df['close'])
        df['lower'] = res[res.columns[0]]
        df['upper'] = res[res.columns[1]]

    def CalcSig(self) -> None:
        df = self.df
        df.loc[df['lower'] >= 9, 'signal'] = 1 * df['lower']
        df.loc[df['upper'] >= 9, 'signal'] = -1 * df['upper']

    def CalcRes(self) -> None:
        signal = self.df.iloc[-1]['signal']
        self.sig = 0 if pd.isna(signal) else signal
        
        if not self.sig: return

        self.sig /= abs(self.sig)
        self.sig *= 1 if abs(signal) >= 12 else 0.5

