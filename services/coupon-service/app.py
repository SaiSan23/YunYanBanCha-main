from flask import Flask, jsonify, request
import mysql.connector
import os
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # 启用 CORS 以允许跨域请求

app.json.ensure_ascii = False

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get('DB_HOST', 'db'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', 'example'),
        database=os.environ.get('DB_NAME', 'testdb'),
        charset='utf8mb4',
        buffered=True
    )

@app.route('/coupons/<int:user_id>', methods=['GET'])
def get_special_user_coupons(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # 查詢該使用者的所有「特殊類型」優惠券，無論是否使用過
        cursor.execute("""
            SELECT 
                C.coupon_id,
                C.code, 
                C.description, 
                C.type, 
                UC.status, 
                UC.assigned_at, 
                UC.used_at
            FROM UserCoupons UC
            JOIN Coupons C ON UC.coupon_id = C.coupon_id
            WHERE UC.user_id = %s AND C.type = '特殊'
        """, (user_id,))
        
        coupons = cursor.fetchall()

        if not coupons:
            return jsonify({'message': '你的包包沒有任何特殊優惠券唷'}), 404

        return jsonify({'coupons': coupons}), 200

    except mysql.connector.Error as e:
        print("🔥 MySQL 錯誤：", e)
        return jsonify({'error': '資料庫錯誤', 'detail': str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route('/coupons/use', methods=['PUT'])
def use_coupon():
    data = request.get_json()
    user_id = data.get('user_id')
    coupon_id = data.get('coupon_id')
    manager = data.get('manager')

    if not user_id or not coupon_id or manager != 'authorized':
        return jsonify({'error': '參數錯誤或未授權'}), 400

    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            # 先查對應 coupon_id
            cursor.execute("""
                SELECT coupon_id FROM Coupons WHERE coupon_id = %s
            """, (coupon_id,))
            coupon = cursor.fetchone()

            if not coupon:
                return jsonify({'error': '找不到優惠券代碼'}), 404

            coupon_id = coupon['coupon_id']

            # 更新使用狀態
            cursor.execute("""
                UPDATE UserCoupons
                SET status = 'used', used_at = %s
                WHERE user_id = %s AND coupon_id = %s
            """, (datetime.now(),user_id, coupon_id))
            conn.commit()

        return jsonify({'message': '已成功使用優惠券'})
    except Exception as e:
        print("🔥 核銷錯誤:", e)
        return jsonify({'error': '伺服器錯誤', 'detail': str(e)}), 500
    finally:
        conn.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
