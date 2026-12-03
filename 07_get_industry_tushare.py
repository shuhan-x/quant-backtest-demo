import os
import tushare as ts
import pandas as pd
from dotenv import load_dotenv

# 1. 加载配置
load_dotenv(override=True, encoding='utf-8-sig')

token = os.getenv("TUSHARE_TOKEN")
pro = ts.pro_api(token)
# 如果是天卡，要加上这行。如果是你自己的账号，可以注释掉这行
#pro._DataApi__http_url = "http://tus.sxdata.top/tu_share/"

print("开始通过 Tushare 获取股票行业分类（只需1次请求）...")

try:
    # 💡 核心：获取基础信息，只需请求 1 次，瞬间返回所有股票
    df = pro.stock_basic(exchange='', list_status='L', fields='ts_code,name,industry')

    # 过滤出我们池子里的股票（可选，其实全存了也没事）
    panel = pd.read_csv('data/panel.csv')
    our_symbols = panel['symbol'].unique().tolist()
    df_filtered = df[df['ts_code'].isin(our_symbols)]

    # 保存
    df_filtered.to_csv('data/stock_industry.csv', index=False)
    print(f"\n✅ 成功获取 {len(df_filtered)} 只股票的行业数据！")
    print(df_filtered.head())
    print("\n行业数据已保存至 data/stock_industry.csv")

except Exception as e:
    print(f"❌ 获取失败，报错信息: {e}")