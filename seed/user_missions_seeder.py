# seeder for 使用者任務進度（依人格分配對應任務，含完成狀態）

from datetime import datetime

def seed(cur):
    # 查出每位使用者的茶型人格（tea_type_id）
    cur.execute("SELECT user_id, tea_type_id FROM QuestionnaireResponses")
    user_types = cur.fetchall()  # list of (user_id, tea_type_id)

    # 查出所有任務，依 tea_type_id 分組
    cur.execute("SELECT mission_id, tea_type_id FROM Missions ORDER BY mission_id")
    missions_by_type = {}
    for mid, tid in cur.fetchall():
        missions_by_type.setdefault(tid, []).append(mid)

    # 指定每位使用者完成的任務數量（其餘未完成）
    complete_plan = {
        1: 6,
        2: 4,
        3: 1,
        4: 6,
        5: 0,
    }

    user_missions = []
    for user_id, tea_type_id in user_types:
        missions = missions_by_type.get(tea_type_id, [])
        completed_count = complete_plan.get(user_id, 0)
        for i, mission_id in enumerate(missions):
            if i < completed_count:
                user_missions.append((user_id, mission_id, "on_complete", datetime.now()))
            else:
                user_missions.append((user_id, mission_id, None, None))

    cur.executemany(
        "INSERT INTO UserMissions (user_id, mission_id, trigger_event, trigger_time) VALUES (%s, %s, %s, %s)",
        user_missions,
    )
    print(f"✅ UserMissions seeded ({len(user_missions)} rows)")
