# seed_all.py

import pymysql
import time
from datetime import date, datetime

from users_seeder import seed as seed_users
from category_seeder import seed as seed_category
from shops_seeder import seed as seed_shops
from tea_types_seeder import seed as seed_tea_types
from questionnaires_seeder import seed as seed_questionnaires
from missions_seeder import seed as seed_missions
from coupons_seeder import seed as seed_coupons
from mission_coupons_seeder import seed as seed_mission_coupons
from questionnaire_responses_seeder import seed as seed_questionnaire_responses
from user_missions_seeder import seed as seed_user_missions
from user_coupons_seeder import seed as seed_user_coupons

DB_CONFIG = dict(
    host="db",
    port=3306,
    user="root",
    password="example",
    database="testdb",
    charset="utf8mb4",
    cursorclass=pymysql.cursors.Cursor,
)

def get_conn(retries=20, delay=3):
    for i in range(retries):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.MySQLError:
            print(f"⚠️ 連線失敗，{delay}秒後重試 ({i+1}/{retries})…")
            time.sleep(delay)
    raise RuntimeError("無法連線到 MySQL，請檢查 db 容器是否啟動")

def main():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            seed_users(cur)
            seed_category(cur)
            seed_shops(cur)
            seed_tea_types(cur)
            seed_questionnaires(cur)
            seed_missions(cur)
            seed_coupons(cur)
            seed_mission_coupons(cur)
            seed_questionnaire_responses(cur)
            seed_user_missions(cur)
            seed_user_coupons(cur)
        conn.commit()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
