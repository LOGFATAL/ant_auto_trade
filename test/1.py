import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats

# 月化回报率数据
monthly_returns = [0.25, 0.01, 0.09, 0.05, 0.10, 0.11, 0.03, 0.14, 0.02, -0.03, 0.02, 0.09, 0.13, 0.04, 0.14, -0.02, 0.07, 0.09, 0.11, -0.06, 0.06, 0.00, 0.24, -0.01, 0.07, 0.07, 0.00, 0.17, 0.00, -0.05, 0.14, -0.02, 0.04, 0.04, 0.07, 0.04, 0.07, -0.05, 0.01, -0.02]

# 计算平均月回报率
mean_return = np.mean(monthly_returns)

# 计算波动率
volatility = np.std(monthly_returns)

# 生成x轴数据
x = np.linspace(mean_return - 4*volatility, mean_return + 4*volatility, 1000)

# 生成正态分布的概率密度函数值
y = stats.norm.pdf(x, mean_return, volatility)

# 绘制正态分布曲线
plt.plot(x, y, label='Normal Distribution')

# 标注1个标准差范围
plt.fill_between(x, y, where=((x >= mean_return - volatility) & (x <= mean_return + volatility)), color='gray', alpha=0.5, label='±1σ (68%)')

# 标注2个标准差范围
plt.fill_between(x, y, where=((x >= mean_return - 2*volatility) & (x <= mean_return + 2*volatility)), color='blue', alpha=0.3, label='±2σ (95%)')

# 标注3个标准差范围
plt.fill_between(x, y, where=((x >= mean_return - 3*volatility) & (x <= mean_return + 3*volatility)), color='green', alpha=0.2, label='±3σ (99.7%)')

# 绘制月化回报率数据点
plt.scatter(monthly_returns, np.zeros_like(monthly_returns), color='red', zorder=5, label='Monthly Returns')

# 添加图例
plt.legend()

# 添加标题和标签
plt.title('Normal Distribution of Monthly Returns with Data Points')
plt.xlabel('Monthly Return')
plt.ylabel('Probability Density')

# 显示图表
plt.show()
