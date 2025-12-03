# seeder for 活動分類

def seed(cur):
    cats = [
        ("SUM", "夏季活動", "夏天陽光充足，是舉辦海邊戲水、露營與各類熱情活動的好時節。", 6, 8)
    ]
    cur.executemany(
        "INSERT INTO Category (code,name,description,start_month,end_month) VALUES (%s,%s,%s,%s,%s)",
        cats,
    )
    print("✅ Category seeded")
