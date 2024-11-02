import os
import enum
from binance.error import ClientError, ServerError
from dingtalkchatbot.chatbot import DingtalkChatbot

from trader import Order
from trader import Trader
from common import utils
from common import logger
from common.defines import order_class, order_status
from config.cfg_mix_sig import MixSigConfig

"""
🔥💧🌀🚫⚠️💬⭐⏰
🟦🟩🟧🟥🟨🟪🟫
"""

class EMJ(enum.Enum):
    OP    = '🔥'         # 开仓
    AP    = '💧'         # 补仓
    FP    = '⚠️'         # 最后补仓
    PP    = '🌀'         # 平仓
    IP    = '🌊'         # 推保
    WARN  = '🚫'         # 错误
    START = '💬'         # 启动
    RPT   = '⭐'         # 日报
    DAE   = '⏰'         # 守护进程
    LV1   = '🔵'         # 信号1
    LV2   = '🟢' * 2     # 信号2
    LV3   = '🟠' * 3     # 信号3
    LV4   = '🔴' * 4     # 信号4


g_lv_tmp = {
    1 : EMJ.LV1,
    2 : EMJ.LV2,
    3 : EMJ.LV3,
    4 : EMJ.LV4,
}


class PlatDingTalk():

    def __init__(self, secret: str, webhook: str):
        self.test = int(os.getenv("TEST_MODE"))
        self.bot = DingtalkChatbot(webhook, secret=secret, pc_slide=True)
        
    def Push(self, title: str, content: str) -> None:
        if self.test:
            logger.info(f'{title} {content}')
            return
        
        try:
            self.bot.send_markdown(title, content)
        except Exception as e:
            logger.error(f'send msg error e:{e}, {title} {content}')
    
    def GetProjectStr(self, sig: int, symbol: str, leverage: int) -> str:
        side    = '做多' if sig == 1 else '做空'
        color   = '#0070cd' if sig == 1 else '#ff0000'
        project = f'> **项目:** {symbol} {leverage}x <font color={color}>{side}</font>\n\n'
        return project
    
    
    def PushStartMessage(self, app) -> None:
        # 启动提醒
        from app.app import AntAutoTrade
        app: AntAutoTrade = app
        emj = EMJ.START.value
        
        rules: list[str] = MixSigConfig().correct_rules.split(',')
        side = f'持仓方向: 单向持仓'
        prules = f'规则: 盈-{rules[0]}, 补-{rules[1]}, 损-{rules[2]}'
        
        lose_rules = ''
        if MixSigConfig().lose_delay != 0:
            lose_rules = f', 输单后 {MixSigConfig().lose_delay}分钟内不开单\n\n'
        
        def GetMixStr() -> str:
            res_str = ''
            mix_info: list[MixSigConfig.MixSigClass] = MixSigConfig().GetItemDict().values()
            for info in mix_info:
                ind_str = ''
                for ind in info.ind_cls.values():
                    if 'td' in ind.name: continue
                    ind_str += f'{ind.name}{ind.arg}-'
                
                # next_str = '\n\n' if info.id != len(mix_info) else ''
                res_str += f'> **信号{info.id}:** {ind_str[:-1]}, 偏-{info.offset*100:.2f}%, 盈-{info.profit*100:.2f}%, 损-{info.stop*100:.2f}%\n\n'
            return res_str
                    
        content = {
            '标题': f'### {emj}**启动提醒**{emj}\n\n',
            '本金': f'> **本金:** {app.user.balance:.6f} USDT\n\n',
            '项目': f'> **项目:** {app.symbol} {app.leverage}x\n\n',
            '详情': f'> **详情:** {side}\n\n',
            '定价': f'> **定价:** {prules}\n\n',
            '时间': f'> **时间:** {utils.GetTimeStrZh()}\n\n',
            '备注': f'> **备注:** 程序将在 {utils.ConvertTime(app.launch_delay)} 后开始运行\n\n',
            '信号': GetMixStr(),
        }
        title = f"{emj}启动提醒_{app.symbol.replace('USDT', '')}"
        self.Push(title, ''.join(content.values()))


    def PushPositionMessage(self, trader: Trader, order: Order) -> None:
        if order.status != order_status.FILLED:
            return
        title = ''
        content = {}
        sb = trader.symbol.replace('USDT', '')
        
        side    = '做多' if trader.sig == 1 else '做空'
        time    = f'> **时间:** {utils.GetTimeStrZh()}\n\n'
        qty     = f'> **数量:** {order.GetQuantity()} {sb}\n\n'
        detail  = f'> **买入:** {order.GetAvgPrice()} USDT\n\n'
        project = self.GetProjectStr(trader.sig, trader.symbol, trader.leverage)
        stop_order = trader.GetFuncOrder(order_class.STOP)
        profit_order = trader.GetFuncOrder(order_class.PROFIT)
            
        if profit_order:
            profit_str = f'> **止盈:** {profit_order.GetPrice()} USDT\n\n'
        else:
            profit_str = f'> **止盈:** {trader.GetTargetInsPirce():.5f} USDT(起推点)\n\n'
            
        if order.cls == order_class.OPEN:
            # 开仓提醒
            emj = EMJ.OP.value
            content = {
                '标题': f'### {emj}**开仓提醒**{emj}\n\n',
                '等级': f'> **等级:** {g_lv_tmp[trader.lv].value}\n\n',
                '项目': project,
                '数量': qty,
                '本金': f'> **本金:** {trader.balance:.4f} USDT\n\n',
                '买入': detail,
                '后补': f'> **后补:** {trader.GetNextOrderPrice(order.cid)} USDT\n\n',
                '止盈': profit_str,
                '时间': time
            }
            title = f'{emj}开仓提醒_{sb}_{side[-1]}_{g_lv_tmp[trader.lv].value}'
        elif order.cls == order_class.POS:
            # 补仓提醒
            emj = EMJ.AP.value
            stop_flag = order.idx == list(trader.pos_orders.values())[-1].idx
            femj = EMJ.FP.value if stop_flag else ''
            next_str = '止损' if stop_flag else '后补'
            next_price = stop_order.GetPrice() if stop_flag else trader.GetNextOrderPrice(order.cid)
            content = {
                '标题': f'### {emj}**补仓提醒**{emj}\n\n',
                '补仓': f'> **补仓:** {order.idx + 1} / {len(trader.pos_orders)}次{femj}\n\n',
                '项目': project,
                '数量': qty,
                '总量': f'> **总量:** {trader.GetTotalExecutedQty()} {sb}\n\n',
                '买入': detail,
                '均价': f'> **均价:** {trader.GetAvgPrice():.5f} USDT\n\n',
                '后补': f'> **{next_str}:** {next_price:.5f} USDT\n\n',
                '止盈': profit_str,
                '时间': time
            }
            title = f'{emj}补仓提醒_{sb}_{side[-1]}_{order.idx + 1} / {len(trader.pos_orders)}仓{femj}'
            
        self.Push(title, ''.join(content.values()))


    def PushInsuranceMessage(self, trader: Trader) -> None:
        emj = EMJ.IP.value
        sb = trader.symbol.replace('USDT', '')
        side = '做多' if trader.sig == 1 else '做空'
        ins_order = trader.GetFuncOrder(order_class.INS)
        offset = abs(trader.ins_price - trader.GetAvgPrice()) / abs(trader.GetAvgPrice())
        project = self.GetProjectStr(trader.sig, trader.symbol, trader.leverage)
        content = {
                '标题': f'### {emj}**推保提醒**{emj}\n\n',
                '项目': project,
                '现价': f'> **现价:** {trader.GetAvgPrice():.5f} USDT\n\n',
                '止盈': f'> **止盈:** {trader.ins_price:.5f} USDT\n\n',
                '偏移': f'> **偏移:** {offset:.2%}\n\n',
                '后推': f'> **后推:** {trader.GetTargetInsPirce(True):.5f} USDT\n\n',
                '数量': f'> **数量:** {trader.GetTotalExecutedQty()} {sb}\n\n',
                '时间': f'> **时间:** {utils.GetTimeStrZh()}\n\n'
        }
        title = f'{emj}推保提醒_{sb}_{side[-1]}_{g_lv_tmp[trader.lv].value}'
        self.Push(title, ''.join(content.values()))


    def PushSettlementMessage(self, trader: Trader, profit: float) -> None:
        sb = trader.symbol.replace('USDT', '')
        side = '多' if trader.sig == 1 else '空'
        project = self.GetProjectStr(trader.sig, trader.symbol, trader.leverage)
        order_time = f'时长({trader.GetOrderTime()})'
        order_counts = f'补仓({trader.GetFilledOrderCounts()}次)'
        
        emj = EMJ.PP.value
        open_order = trader.GetFuncOrder(order_class.OPEN)
        close_order, close_type = trader.GetStopInfo()
        
        offset = abs(close_order.GetAvgPrice() - open_order.GetAvgPrice()) / abs(open_order.GetAvgPrice())
        content = {
                '标题': f'### {emj}**平仓提醒**{emj}\n\n',
                '项目': project,
                '类型': f'> **类型:** {close_type}\n\n',
                '总量': f'> **总量:** {trader.GetTotalExecutedQty()} {sb}\n\n',
                '卖出': f'> **卖出:** {close_order.GetAvgPrice()} USDT(实际偏移 {offset:.2%})\n\n',
                '盈亏': f'> **盈亏:** {profit:.6f} USDT(已扣除手续费)\n\n',
                '统计': f'> **统计:** {order_time} | {order_counts}\n\n',
                '时间': f'> **时间:** {utils.GetTimeStrZh()}\n\n'
        }
        title = f'{emj}平仓提醒_{sb}_{side}'

        self.Push(title, ''.join(content.values()))


    def PushErrorMessage(self, trader: Trader, e) -> None:
        if isinstance(e, ClientError):
            cerr: ClientError = e
            code = cerr.error_code
            status = cerr.status_code
            message = cerr.error_message
        elif isinstance(e, ServerError):
            serr: ServerError = e
            code = serr.args
            status = serr.status_code
            message = serr.message
        else:
            return
        
        emj = EMJ.WARN.value
        project = self.GetProjectStr(trader.sig, trader.symbol, trader.leverage)
        content = {
                '标题'  : f'### {emj}**错误提醒**{emj}\n\n',
                '项目'  : project,
                '类型'  : f'> **类型:** {e.__class__.__name__} {status} {code}\n\n',
                '详情'  : f'> **详情:** {message}\n\n',
                '时间'  : f'> **时间:** {utils.GetTimeStrZh()}\n\n',
                '备注'  : f'> **备注:** 请判断是否需要人为介入\n\n',
        }

        title = f'{emj}错误提醒_{trader.symbol}_{trader.lv}'
        self.Push(title, ''.join(content.values()))


    def PushDaemonMessage(self, status: str, report_dict: dict) -> None:
        emj = EMJ.DAE.value
        content = {'标题' : f'### {emj}**状态提醒**{emj}\n\n'}
        for key, value in report_dict.items():
            content[key] = f'> **{key}:** {value}\n\n'

        title = f"{emj}状态提醒_{status}"
        self.Push(title, ''.join(content.values()))


    def PushReportMessage(self, symbol: str, report_dict: dict) -> None:
        emj = EMJ.RPT.value
        content = {'标题' : f'### {emj}**AATS 量化日报**{emj}\n\n'}
        for key, value in report_dict.items():
            content[key] = f'> **{key}:** {value}\n\n'

        title = f"{emj}量化日报_{symbol.replace('USDT', '')}_am8:00"
        self.Push(title, ''.join(content.values()))
