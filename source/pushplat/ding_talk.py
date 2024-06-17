from dingtalkchatbot.chatbot import DingtalkChatbot

from trader import Order
from trader import Trader
from common import utils
from common.defines import order_type, order_status

g_lv_tmp = {
    1 : '🟦',
    2 : '🟩🟩',
    3 : '🟧🟧🟧',
    4 : '🟥🟥🟥🟥',
}


class PlatDingTalk():

    def __init__(self, secret: str, webhook: str):
        self.bot = DingtalkChatbot(webhook, secret=secret, pc_slide=True)
        
    
    def Push(self, title: str, content: str) -> None:
        self.bot.send_markdown(title, content)
    

    def PushPositionMessage(self, trader: Trader, order: Order) -> None:
        if order.status != order_status.FILLED:
            return
        title = ''
        content = {}
        sb = trader.symbol.replace('USDT', '')
        
        side    = '做多' if trader.sig == 1 else '做空'
        color   = '#0070cd' if trader.sig == 1 else '#ff0000'
        time    = f'> **时间:** {utils.GetTimeStrZh()}\n\n'
        qty     = f'> **数量:** {order.GetQuantity()} {sb}\n\n'
        detail  = f'> **详情:** 买入价格: {order.GetAvgPrice()} USDT\n\n'
        project = f'> **项目:** {trader.symbol} <font color={color}>{side}</font>\n\n'
        if order.type == order_type.MARKET:
            # 开仓提醒
            content = {
                '标题': f'### **开仓提醒{trader.leverage}x**\n\n',
                '等级': f'> **等级: {g_lv_tmp[trader.lv]}**\n\n',
                '项目': project,
                '详情': detail,
                '数量': qty,
                '时间': time
            }
            title = f'开仓提醒_{sb}_{side[-1]}_{g_lv_tmp[trader.lv]}'
        elif order.type == order_type.LIMIT:
            # 补仓提醒
            content = {
                '标题': f'### **补仓提醒{trader.leverage}x**\n\n',
                '补仓': f'> **补仓: {order.idx}次**\n\n',
                '项目': project,
                '详情': detail,
                '数量': qty,
                '总量': f'> **总量: {trader.GetTotalExecutedQty()} {sb}**\n\n',
                '均价': f'> **均价: {trader.GetAvgPrice()} USDT**\n\n',
                '时间': time
            }
            title = f'补仓提醒_{sb}_{order.idx}仓'
            
        self.Push(title, ''.join(content.values()))


    def PushSettlementMessage(self, trader: Trader, profit: float) -> None:
        sb = trader.symbol.replace('USDT', '')
        side = '多' if trader.sig == 1 else '空'
        title = f'平仓提醒_{sb}_{side}_{g_lv_tmp[trader.lv]}'
        
        side   = '做多' if trader.sig == 1 else '做空'
        color  = '#0070cd' if trader.sig == 1 else '#ff0000'
        project = f'> **项目:** {trader.symbol} <font color={color}>{side}</font>\n\n',
        
        close_order = trader.profit_order if profit > 0 else trader.stop_order
        content = {
                '标题': f'### **平仓提醒{trader.leverage}x**\n\n',
                '项目': project,
                '详情': f'> **详情:** 卖出价格: {close_order.GetAvgPrice()} USDT\n\n',
                '数量': f'> **总量: {trader.GetTotalExecutedQty()} {sb}**\n\n',
                '盈亏': f'> **盈亏: {profit} USDT(已扣除手续费)**\n\n',
                '统计': f'> **统计: 共计补仓 {trader.GetFilledOrderCounts()} 次**\n\n',
                '时间': f'> **时间:** {utils.GetTimeStrZh()}\n\n'
        }

        self.Push(title, ''.join(content.values()))
