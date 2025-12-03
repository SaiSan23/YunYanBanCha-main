# seeder for 茶鋪資料

def seed(cur):
    shops = [
        ("拾參村",),
        ("蜒仔紅無毒茶園",),
        ("森林紅茶",),
        ("正美茶棧",),
        ("澀水皇茶",),
    ]
    cur.executemany("INSERT INTO Shops (name) VALUES (%s)", shops)
    print("✅ Shops seeded")
