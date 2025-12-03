# seeder for 任務（依茶葉類型 + 拍照地點 + 店家順序）

def seed(cur):
    # 取得茶型人格資料
    cur.execute("SELECT tea_type_id, name FROM TeaPersonalityTypes")
    tea_types = cur.fetchall()

    # 取得店家名稱（餐飲任務用）
    cur.execute("SELECT name FROM Shops ORDER BY shop_id")
    shops = [r[0] for r in cur.fetchall()]
    num_shops = len(shops)

    # 拍照地點（15 個不重複）
    photo_locations = [
        "小半天借問站", "小半天石馬公園", "小半天觀景台",
        "長源圳生態步道", "孟宗竹林古戰場", "武田農場",
        "澀水森林步道", "奧萬大", "桃米休閒農業區",
        "杉林溪森林生態渡假園區", "溪頭自然教育園區", "忘憂森林",
        "鳳凰谷鳥園生態園區", "武岫農圃", "活盆地",
    ]
    photo_index = 0  # 控制地點遞增

    missions = []

    for i, (tid, name) in enumerate(tea_types):
        # 3 筆拍照任務（不重複地點）
        for _ in range(2):
            location = photo_locations[photo_index % len(photo_locations)]
            missions.append((tid, f"在{location}拍照留念", "拍照"))
            photo_index += 1

        # 2 筆餐飲任務（店家依照輪替規則）
        for offset in range(2):
            shop_index = (i + offset) % num_shops
            shop = shops[shop_index]
            missions.append((tid, f"去{shop}買一杯來消暑一下吧", "餐飲"))

        # 再加 1 拍照 + 1 餐飲
        location = photo_locations[photo_index % len(photo_locations)]
        missions.append((tid, f"在{location}拍照留念", "拍照"))
        photo_index += 1

        shop_index = (i + 2) % num_shops
        shop = shops[shop_index]
        missions.append((tid, f"去{shop}買一杯來消暑一下吧", "餐飲"))

    cur.executemany(
        "INSERT INTO Missions (tea_type_id, title, type) VALUES (%s, %s, %s)",
        missions,
    )
    print(f"✅ Missions seeded ({len(missions)} rows)")
