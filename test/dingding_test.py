from dingtalkchatbot.chatbot import DingtalkChatbot

secret = "SECb4299f67cf2c32e4265a9348ebfc2456ccdc61cf07c49db8dbbfe5148e71511f"
webhook = "https://oapi.dingtalk.com/robot/send?access_token=960945dc5c1e08cb5a8ebf77602437ff712861061f8310f2b9d5ffbe1338c399"

bot = DingtalkChatbot(webhook, secret=secret, pc_slide=True)

content = {
    '标题': f'### **提醒**\n\n🔥💧🌀🚫'
}

bot.send_markdown('12312🔥💧🌀🚫', ''.join(content.values()))