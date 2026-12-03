import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

print("开始执行【行业中性化动量因子】分层回测...")

# 1. 读取动量数据
df = pd.read_csv('data/factor_data_momentum.csv')
df['date'] = pd.to_datetime(df['date'])

# 2. 去极值
df['next_month_ret'] = np.clip(df['next_month_ret'], -0.3, 0.3)

def assign_group(x):
    return pd.qcut(x, 5, labels=False, duplicates='drop') + 1

# 3. 按中性化后的动量因子分组
df['group'] = df.groupby('date')['factor_neutral_mom'].transform(assign_group)
group_returns = df.groupby(['date', 'group'])['next_month_ret'].mean().unstack()

nav = (1 + group_returns.fillna(0)).cumprod()

plt.figure(figsize=(10, 6))
for group in nav.columns:
    plt.plot(nav.index, nav[group], label=f'Group {group}')

plt.title('行业中性化动量因子分层回测净值曲线')
plt.xlabel('日期')
plt.ylabel('累计净值')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)

plt.savefig('data/layered_nav_momentum.png', dpi=300, bbox_inches='tight')
print("分层回测图表已保存至 data/layered_nav_momentum.png")
plt.show()