# seeder for 問卷題目（單一分類 + 含四個選項）

def seed(cur):
    category_id = 1
    questions = [
        (
            category_id,
            "當你在炎熱的夏天路邊有一家攤販，你會選擇",
            "清涼解渴的飲料",
            "冰涼凍感的冰棒",
            "平靜心情的熱茶",
            "你只想來吹冷氣",
        ),
        (
            category_id,
            "你走進一條森林步道避暑，突然後面傳來一聲音，你覺得那是",
            "風聲",
            "鳥叫",
            "其他觀光客",
            "後面有車",
        ),
        (
            category_id,
            "你走到一座小山頂，看著風景你想",
            "靜靜欣賞",
            "拍張照",
            "大喊",
            "吟詩",
        ),
        (
            category_id,
            "當你要結束一段旅程，你要一件物品代表這段回憶你會選擇",
            "一張相片",
            "一串鑰匙圈",
            "一個地區特產",
            "默默記在心中",
        ),
    ]

    cur.executemany(
        "INSERT INTO Questionnaires (category_id, title, option_a, option_b, option_c, option_d) VALUES (%s, %s, %s, %s, %s, %s)",
        questions,
    )
    print("✅ Questionnaires seeded")
