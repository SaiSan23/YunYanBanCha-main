# seeder for 茶葉人格類型（分數區間：4~16）

def seed(cur):
    pts = [
        ("DONGDING", "凍頂型", "內斂細緻，氣質溫潤如茶香，具有堅持與深度。", "/images/dongding.png", 4, 6),
        ("JINXUAN", "金萱型", "溫柔可親，帶有自然的甜味，擅長營造舒適氛圍。", "/images/jinxuan.png", 7, 9),
        ("ASSAM", "阿薩姆型", "熱情率直，富有生命力，是團體中的行動派。", "/images/assam.png", 10, 12),
        ("RUBY", "紅玉型", "獨立鮮明，散發自信魅力，擁有獨到見解與品味。", "/images/ruby.png", 13, 14),
        ("HONEYBLACK", "蜜香型", "外柔內剛，擁有療癒力，善於傾聽與陪伴。", "/images/honeyblack.png", 15, 16),
    ]
    cur.executemany(
        "INSERT INTO TeaPersonalityTypes (code, name, description, image_url, min_score, max_score) VALUES (%s,%s,%s,%s,%s,%s)",
        pts,
    )
    print("✅ TeaPersonalityTypes seeded")
