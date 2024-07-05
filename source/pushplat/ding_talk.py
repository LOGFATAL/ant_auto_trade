import enum
from binance.error import ClientError, ServerError
from dingtalkchatbot.chatbot import DingtalkChatbot

from trader import Order
from trader import Trader
from common import utils
from common.defines import order_type, order_status


"""
🔥💧🌀🚫⚠️💬
🟦🟩🟧🟥🟨🟪🟫
"""

class EMJ(enum.Enum):
    OP    = '🔥'         # 开仓
    AP    = '💧'         # 补仓
    FP    = '⚠️'         # 最后补仓
    PP    = '🌀'         # 平仓
    WARN  = '🚫'         # 错误
    START = '💬'         # 启动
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
        self.bot = DingtalkChatbot(webhook, secret=secret, pc_slide=True)
        
    def Push(self, title: str, content: str) -> None:
        self.bot.send_markdown(title, content)
    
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
        content = {
            '标题': f'### {emj}**启动提醒**{emj}\n\n',
            '本金': f'> **本金:** {app.user.balance:.6f} USDT\n\n',
            '项目': f'> **项目:** {app.symbol} {app.leverage}x 单向持仓\n\n',
            '时间': f'> **时间:** {utils.GetTimeStrZh()}\n\n',
            '备注': f'> **备注:** 程序将在 {utils.ConvertTime(app.launch_delay)} 后开始运行\n\n',
        }
        title = f'{emj}启动提醒'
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
        if order.type == order_type.MARKET:
            # 开仓提醒
            emj = EMJ.OP.value
            content = {
                '标题': f'### {emj}**开仓提醒**{emj}\n\n',
                '等级': f'> **等级:** {g_lv_tmp[trader.lv].value}\n\n',
                '项目': project,
                '数量': qty,
                '买入': detail,
                '止盈': f'> **止盈:** {trader.profit_order.GetPrice()} USDT\n\n',
                '本金': f'> **本金:** {trader.balance:.4f} USDT\n\n',
                '时间': time
            }
            title = f'{emj}开仓提醒_{sb}_{side[-1]}_{g_lv_tmp[trader.lv].value}'
        elif order.type == order_type.LIMIT:
            # 补仓提醒
            emj = EMJ.AP.value
            femj = ''  if order.idx != list(trader.orders.values())[-1].idx else EMJ.FP.value
            content = {
                '标题': f'### {emj}**补仓提醒**{emj}\n\n',
                '补仓': f'> **补仓:** {order.idx} / {len(trader.orders) - 1}次{femj}\n\n',
                '项目': project,
                '数量': qty,
                '总量': f'> **总量:** {trader.GetTotalExecutedQty()} {sb}\n\n',
                '买入': detail,
                '止盈': f'> **止盈:** {trader.profit_order.GetPrice()} USDT\n\n',
                '均价': f'> **均价:** {trader.GetAvgPrice():.5f} USDT\n\n',
                '时间': time
            }
            title = f'{emj}补仓提醒_{sb}_{order.idx} / {len(trader.orders) - 1}仓{femj}'
            
        self.Push(title, ''.join(content.values()))


    def PushSettlementMessage(self, trader: Trader, profit: float) -> None:
        sb = trader.symbol.replace('USDT', '')
        side = '多' if trader.sig == 1 else '空'
        project = self.GetProjectStr(trader.sig, trader.symbol, trader.leverage)
        order_time = f'时长({trader.GetOrderTime()})'
        order_counts = f'补仓({trader.GetFilledOrderCounts() - 1}次)'
        
        if trader.revese_order and trader.revese_order.status == order_status.FILLED:
            close_type = '市价平仓'
            close_order = trader.revese_order
        elif trader.protect_order and trader.protect_order.status == order_status.FILLED:
            close_type = '保底止损'
            close_order = trader.protect_order
        elif trader.profit_order and trader.profit_order.status == order_status.FILLED:
            close_type = '限价止盈'
            close_order = trader.profit_order
        elif trader.stop_order and trader.stop_order.status == order_status.FILLED:
            close_type = '限价止损'
            close_order = trader.stop_order
        
        emj = EMJ.PP.value
        content = {
                '标题': f'### {emj}**平仓提醒**{emj}\n\n',
                '项目': project,
                '类型': f'> **类型:** {close_type}\n\n',
                '详情': f'> **卖出:** {close_order.GetAvgPrice()} USDT\n\n',
                '数量': f'> **总量:** {trader.GetTotalExecutedQty()} {sb}\n\n',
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