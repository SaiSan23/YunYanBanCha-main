# seeder for 使用者與特殊優惠券的關聯（支援使用狀態與時間）

from datetime import datetime

def seed(cur):
    # 取得所有特殊優惠券
    cur.execute("SELECT coupon_id FROM Coupons WHERE type = '特殊'")
    special_coupons = [r[0] for r in cur.fetchall()]

    if not special_coupons:
        print("⚠️ 無特殊類型優惠券，跳過 UserCoupons 建立")
        return

    # 查出完成任務數的使用者
    cur.execute("""
        SELECT user_id, COUNT(*) AS completed
        FROM UserMissions
        WHERE trigger_event = 'on_complete'
        GROUP BY user_id
    """)
    completion = {user_id: count for user_id, count in cur.fetchall()}

    # 只取完成6個任務的使用者
    eligible_users = [uid for uid, count in completion.items() if count == 6]

    # 建立資料，每筆券預設狀態為未使用
    uc = []
    for user_id in eligible_users:
        for coupon_id in special_coupons:
            uc.append((user_id, coupon_id, datetime.now(), 'unused', None))

    cur.executemany(
        "INSERT INTO UserCoupons (user_id, coupon_id, assigned_at, status, used_at) VALUES (%s, %s, %s, %s, %s)",
        uc,
    )
    print(f"✅ UserCoupons seeded ({len(uc)} rows)")
