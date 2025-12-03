# seeder for 任務綁定優惠券

def seed(cur):
    mc = []

    # 查詢所有餐飲任務（含任務 ID 和店名）
    cur.execute("SELECT mission_id, title FROM Missions WHERE type = '餐飲'")
    missions = cur.fetchall()

    # 建立：店名 -> shop_id 對照表
    cur.execute("SELECT shop_id, name FROM Shops")
    shop_map = {name: shop_id for shop_id, name in cur.fetchall()}

    # 建立：shop_id -> coupon_id 對照表（僅取第一筆一般類型優惠券）
    cur.execute("SELECT coupon_id, shop_id FROM Coupons WHERE type = '一般'")
    coupon_map = {}
    for cid, sid in cur.fetchall():
        if sid not in coupon_map:
            coupon_map[sid] = cid  # 每店取一張優惠券（優先選擇第一筆）

    # 建立任務與優惠券配對
    for mission_id, title in missions:
        for shop_name in shop_map:
            if shop_name in title:
                shop_id = shop_map[shop_name]
                if shop_id in coupon_map:
                    coupon_id = coupon_map[shop_id]
                    mc.append((mission_id, coupon_id))
                break

    cur.executemany(
        "INSERT INTO MissionCoupons (mission_id, coupon_id) VALUES (%s,%s)",
        mc,
    )
    print(f"✅ MissionCoupons seeded ({len(mc)} rows)")
