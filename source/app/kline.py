import pandas as pd

from common import logger
from common import defines


class Kline:

    def __init__(self, itv: str) -> None:
        self.itv: str = itv
        self.df: pd.DataFrame = pd.DataFrame(columns=[col.name for col in defines.ekline])
        
    def Reset(self) -> None:
        self.df.drop(self.df.index, inplace=True)

    def GetArgs(self) -> dict:
        res_dict = {'interval': self.itv, 'limit': 1 if len(self.df) > 0 else 50}

        return res_dict

    def GetKlines(self) -> pd.DataFrame:
        if len(self.df) == 0:
            return pd.DataFrame()

        return self.df.copy()

    def AddKlines(self, kline: list) -> bool:
        insert_flag = False
        for elem in kline:
            res_row: pd.Series = self.df.loc[self.df['time'] == elem[0]]
            insert_flag = res_row.empty

            if res_row.empty:
                self.df.loc[len(self.df)] = elem
            else:
                self.df.loc[self.df['time'] == elem[0]] = elem

        self.CutKlines()
        return insert_flag

    def CutKlines(self) -> None:
        if len(self.df) < defines.g_kline_limit_len:
            return

        self.df = self.df.iloc[50:].reset_index(drop=True)
        logger.debug(f'CutKlines: itv={self.itv}')

    def GetTime(self) -> int:
        if self.df.empty: return 0

        row = self.df.iloc[-1]
        return int(row['time'])

    def GetPrice(self) -> float:
        if self.df.empty: return 0

        row = self.df.iloc[-1]
        return row['close']