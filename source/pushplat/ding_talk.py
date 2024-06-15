from dingtalkchatbot.chatbot import DingtalkChatbot

from trader import Order
from common import utils
from common.defines import order_type, order_status

level_tmp = {
    1 : '🔵',
    2 : '🟢🟢',
    3 : '🟠🟠🟠',
    4 : '🔴🔴🔴🔴',
}

content_template = {
    'title'     : '### **开仓提醒**\n\n',
    'level'     : '> **等级: {}**\n\n',
    'symbol'    : '> **产品:** {} {}\n\n',
    'detail'    : '> **详情:** 买入价格: {}USDT\n\n',
    'quantity'  : '> **数量:** {} DOGE\n\n',
    'time'      : '> **时间:** {}\n\n',
    'desc'      : '> **备注:** {}\n\n',
}


class PlatDingTalk():

    def __init__(self, webhook: str, secret: str):
        self.bot = DingtalkChatbot(webhook, secret=secret, pc_slide=True)
        
    
    def Push(self, title: str, content: str) -> None:
        self.bot.send_markdown(title, content)
    

    def PushPositionMessage(self, symbol: str, lv: int, sig: int, order: Order) -> None:
        if order.status != order_status.FILLED:
            return
        title = ''
        content = {}
        short_sb = symbol[:4]
        
        side   = '做多' if sig == 1 else '做空'
        color  = '#0070cd' if sig == 1 else '#ff0000'
        symbol = f'> **产品:** {symbol} <font color={color}>{side}</font>\n\n',
        qty    = f'> **数量:** {order.GetQuantity()} {short_sb}\n\n'
        time   = f'> **时间:** {utils.GetTimeStrZh()}\n\n'
        detail = f'> **详情:** 买入价格: {order.GetAvgPrice()}USDT\n\n'
        if order.type == order_type.MARKET:
            # 开仓提醒
            content = {
                '标题': '### **开仓提醒**\n\n',
                '等级': f'> **等级: {level_tmp[lv]}**\n\n',
                '项目': symbol,
                '详情': detail,
                '数量': qty,
                '时间': time
            }
            title = f'开仓提醒_{short_sb}_{side[-1]}_{level_tmp[lv]}'
        elif order.type == order_type.LIMIT:
            # 补仓提醒
            content = {
                '补仓': f'> **补仓: {order.idx}次**\n\n',
                '项目': symbol,
                '详情': detail,
                '数量': qty,
                '时间': time
            }
            title = f'补仓提醒_{short_sb}_{order.idx}仓'
            
        self.Push(title, ''.join(content.values()))


    def PushSettlementMessage(self, symbol: str, lv: int, sig: int, profit: float) -> None:
        pass
    

if __name__ == '__main__':
    webhook = 'https://oapi.dingtalk.com/robot/send?access_token=960945dc5c1e08cb5a8ebf77602437ff712861061f8310f2b9d5ffbe1338c399'
    secret = 'SECb4299f67cf2c32e4265a9348ebfc2456ccdc61cf07c49db8dbbfe5148e71511f'
    bot = PlatDingTalk()

    info1 = {
            'title'     : '### **测试测试**\n\n',
            'level'     : '> **等级: {}**\n\n',
            'symbol'    : '> **产品:** {} {}\n\n',
            'detail'    : '> **详情:** 买入价格: {}USDT\n\n',
            'quantity'  : '> **数量:** {} DOGE\n\n',
            'time'      : '> **时间:** {}\n\n',
            'desc'      : '> **备注:** {}\n\n',
        }
    bot.SendMarkDown(info1)
