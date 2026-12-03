import pandas as pd
import numpy as np

print("开始计算行业中性化后的反转因子...")

# 1. 读取面板数据和行业数据
panel = pd.read_csv('data/panel.csv')
panel['date'] = pd.to_datetime(panel['date'])
industry = pd.read_csv('data/stock_industry.csv')

# 2. 💡 稳健的合并方式：用字典映射，绝不出错
industry_dict = dict(zip(industry['ts_code'], industry['industry']))
panel['industry'] = panel['symbol'].map(industry_dict)
# 如果有些股票没匹配到行业，填补为 '未知'
panel['industry'] = panel['industry'].fillna('未知')

# 3. 计算每个月的真实收益（复利）
panel['month'] = panel['date'].dt.to_period('M')
monthly_ret = panel.groupby(['symbol', 'month'])['pct_chg'].apply(
    lambda x: (1 + x / 100).prod() - 1
).reset_index(name='month_ret')

# 4. 提取每个月最后一个交易日的数据（月末快照）
monthly = panel.groupby(['symbol', 'month'], as_index=False).tail(1).copy()

# 5. 将月度收益合并回月度快照中
monthly = pd.merge(monthly, monthly_ret, on=['symbol', 'month'], how='left')
monthly = monthly.sort_values(['symbol', 'date']).reset_index(drop=True)

# 6. 算原始反转因子（上个月跌得越惨，得分越高）
monthly['factor_reversal'] = -monthly['month_ret']
# 算下个月的真实收益
monthly['next_month_ret'] = monthly.groupby('symbol')['month_ret'].shift(-1)

# ==========================================
# 💡 核心：行业中性化（行业内去均值法）
# ==========================================
# 每个月，在每个行业内部，用股票的反转因子减去该行业的平均反转因子
# 这样剥离了行业整体涨跌带来的 Beta，只留选股 Alpha
monthly['factor_neutral'] = monthly.groupby(['month', 'industry'])['factor_reversal'].transform(
    lambda x: x - x.mean()
)

# 7. 清理空值（比如上市不满1个月的，或者没有下个月收益的）
factor_data = monthly.dropna(subset=['factor_neutral', 'next_month_ret']).copy()

print(f"\n数据清洗后总行数: {len(factor_data)}")
factor_data.to_csv('data/factor_data_neutral.csv', index=False)
print("行业中性化因子计算完成，已保存至 data/factor_data_neutral.csv！")