# seeder for 優惠券

from datetime import date

def seed(cur):
    # 對照店名與其 shop_id（確保與 Shops 資料表一致）
    cur.execute("SELECT shop_id, name FROM Shops")
    shop_map = {name: shop_id for shop_id, name in cur.fetchall()}

    coupons = [
        (shop_map["拾參村"], "SPR", "一般", "拾參村冰茶消暑優惠", date(2025, 6, 1), date(2025, 8, 31)),
        (shop_map["蜒仔紅無毒茶園"], "SPR", "一般", "蜒仔紅無毒茶園夏日折扣", date(2025, 6, 1), date(2025, 8, 31)),
        (shop_map["森林紅茶"], "SPR", "一般", "森林紅茶涼感飲品優惠", date(2025, 6, 1), date(2025, 8, 31)),
        (shop_map["正美茶棧"], "SPR", "一般", "正美茶棧指定飲品折價", date(2025, 6, 1), date(2025, 8, 31)),
        (shop_map["澀水皇茶"], "SPR", "一般", "澀水皇茶指定品項夏季優惠", date(2025, 6, 1), date(2025, 8, 31)),
        (shop_map["澀水皇茶"], "SPR", "特殊", "澀水皇茶限時特惠", date(2025, 6, 1), date(2025, 8, 31)),
    ]

    cur.executemany(
        "INSERT INTO Coupons (shop_id, code, type, description, start_date, end_date) VALUES (%s,%s,%s,%s,%s,%s)",
        coupons,
    )
    print("✅ Coupons seeded")
