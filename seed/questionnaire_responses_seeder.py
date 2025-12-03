# seeder for 問卷回覆紀錄（配合 4~16 分區間）

def seed(cur):
    # 根據目前茶型人格分數級距：
    # DONGDING: 4–6
    # JINXUAN: 7–9
    # ASSAM: 10–12
    # RUBY: 13–14
    # HONEYBLACK: 15–16

    responses = [
        (1, 1, 1, 5),   # user_id=1，屬於 DONGDING 型（score=5）
        (2, 1, 2, 8),   # user_id=2，屬於 JINXUAN 型（score=8）
        (3, 1, 3, 11),  # user_id=3，屬於 ASSAM 型（score=11）
        (4, 1, 4, 13),  # user_id=4，屬於 RUBY 型（score=13）
        (5, 1, 5, 16),  # user_id=5，屬於 HONEYBLACK 型（score=16）
    ]

    cur.executemany(
        "INSERT INTO QuestionnaireResponses (user_id, category_id, tea_type_id, score) VALUES (%s, %s, %s, %s)",
        responses,
    )
    print("✅ QuestionnaireResponses seeded")
