import pandas as pd

print("开始计算【1个月动量因子】（行业中性化版）...")

# 1. 读取面板数据和行业数据
panel = pd.read_csv('data/panel.csv')
panel['date'] = pd.to_datetime(panel['date'])
industry = pd.read_csv('data/stock_industry.csv')

industry_dict = dict(zip(industry['ts_code'], industry['industry']))
panel['industry'] = panel['symbol'].map(industry_dict)
panel['industry'] = panel['industry'].fillna('未知')

# 2. 算月度真实收益
panel['month'] = panel['date'].dt.to_period('M')
monthly_ret = panel.groupby(['symbol', 'month'])['pct_chg'].apply(
    lambda x: (1 + x / 100).prod() - 1
).reset_index(name='month_ret')

# 3. 提取月末快照并合并收益
monthly = panel.groupby(['symbol', 'month'], as_index=False).tail(1).copy()
monthly = pd.merge(monthly, monthly_ret, on=['symbol', 'month'], how='left')
monthly = monthly.sort_values(['symbol', 'date']).reset_index(drop=True)

# 4. 💡 核心改变：动量因子 = 上个月涨得越好，得分越高（去掉了负号）
monthly['factor_mom'] = monthly['month_ret']
monthly['next_month_ret'] = monthly.groupby('symbol')['month_ret'].shift(-1)

# 5. 行业中性化
monthly['factor_neutral_mom'] = monthly.groupby(['month', 'industry'])['factor_mom'].transform(
    lambda x: x - x.mean()
)

# 6. 清理空值并保存
factor_data = monthly.dropna(subset=['factor_neutral_mom', 'next_month_ret']).copy()
factor_data.to_csv('data/factor_data_momentum.csv', index=False)
print(f"计算完成！共 {len(factor_data)} 行，已保存至 data/factor_data_momentum.csv")