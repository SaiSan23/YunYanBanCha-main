from flask import Flask, jsonify, request
import mysql.connector
import os
from flask_cors import CORS
from datetime import datetime
import requests
import json

app = Flask(__name__)
CORS(app)  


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

@app.route('/missions/<int:user_id>', methods=['GET'])
def get_all_user_missions(user_id):
    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT UM.mission_id, UM.trigger_event, UM.trigger_time,
                       M.title, M.type
                FROM UserMissions UM
                JOIN Missions M ON UM.mission_id = M.mission_id
                WHERE UM.user_id = %s
                ORDER BY UM.mission_id
            """, (user_id,))
            user_missions = cursor.fetchall()

        mission_list = []
        for mission in user_missions:
            with conn.cursor(dictionary=True) as coupon_cursor:
                coupon_cursor.execute("""
                    SELECT C.code, C.description
                    FROM MissionCoupons MC
                    JOIN Coupons C ON MC.coupon_id = C.coupon_id
                    WHERE MC.mission_id = %s
                """, (mission['mission_id'],))
                coupon = coupon_cursor.fetchone()

            mission_list.append({
                'mission_id': mission['mission_id'],
                'title': mission['title'],
                'type': mission['type'],
                'trigger_event': mission['trigger_event'],
                'trigger_time': mission['trigger_time'],
                'is_completed': mission['trigger_event'] == 'on_complete',
                'coupon': coupon
            })

        return jsonify({
            'user_id': user_id,
            'missions': mission_list
        })

    except Exception as e:
        print("🚨 發生錯誤:", e)
        return jsonify({'error': '伺服器錯誤', 'detail': str(e)}), 500

    finally:
        conn.close()

@app.route('/missions/coupon/<int:user_id>/<int:mission_id>', methods=['GET'])
def recommend_mission_coupon(user_id, mission_id):
    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor1:
            cursor1.execute("""
                SELECT * FROM UserMissions
                WHERE mission_id = %s AND user_id = %s
            """, (mission_id, user_id))
            result = cursor1.fetchone()

        if not result:
            return jsonify({'error': '此人並沒有此對應任務'}), 404

        with conn.cursor(dictionary=True) as cursor2:
            cursor2.execute("""
                SELECT * FROM MissionCoupons
                WHERE mission_id = %s
            """, (mission_id,))
            result = cursor2.fetchone()

        if not result:
            return jsonify({'error': '此任務無對應優惠券'}), 404

        coupon_id = result['coupon_id']
        with conn.cursor(dictionary=True) as cursor3:
            cursor3.execute("""
                SELECT *
                FROM Coupons
                WHERE coupon_id = %s
            """, (coupon_id,))
            coupon_data = cursor3.fetchone()

        if not coupon_data:
            return jsonify({'error': '此優惠券不存在'}), 404

        shop_id = coupon_data['shop_id']
        with conn.cursor(dictionary=True) as cursor4:
            cursor4.execute("""
                SELECT *
                FROM Shops
                WHERE shop_id = %s
            """, (shop_id,))
            shop_data = cursor4.fetchone()
        
        if not shop_data:
            return jsonify({'error': '此商店不存在'}), 404

        return jsonify({
            'user_id': user_id,
            'coupon_id': coupon_id,
            'coupon_shop': shop_data['name'],
            'coupon_des': coupon_data['description'],
            'coupon_start': coupon_data['start_date'],
            'coupon_end': coupon_data['end_date']
        })
    
    except Exception as e:
        print("🚨 發生錯誤:", e)
        return jsonify({'error': '伺服器錯誤', 'detail': str(e)}), 500

    finally:
        conn.close()

# 打卡任務完成
@app.route('/missions/camera/<int:user_id>/<int:mission_id>', methods=['GET'])
def update_mission_camera(user_id, mission_id):
    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor1:
            cursor1.execute("""
                SELECT * FROM UserMissions
                WHERE mission_id = %s AND user_id = %s
            """, (mission_id, user_id))
            result = cursor1.fetchone()

        if not result:
            return jsonify({'error': '此人並沒有此對應任務'}), 404

        with conn.cursor(dictionary=True) as cursor2:
            cursor2.execute("""
                UPDATE UserMissions 
                SET trigger_event = %s, trigger_time = %s
                WHERE mission_id = %s AND user_id = %s
            """, ('on_complete', datetime.now(), mission_id, user_id))
            
            # 檢查是否有任何行被更新
            if cursor2.rowcount == 0:
                return jsonify({'error': '更新失敗，可能是資料不存在'}), 404

        conn.commit()
        return jsonify({'message': '打卡任務已完成', 'affected_rows': cursor2.rowcount})
    
    except Exception as e:
        print("🚨 發生錯誤:", e)
        return jsonify({'error': '伺服器錯誤', 'detail': str(e)}), 500

    finally:
        conn.close()

# 任務完成
@app.route('/missions/coupon/', methods=['PUT'])
def update_mission_complete():
    data = request.get_json()

    if not data or not data.get('manager') or not data.get('user_id') or not data.get('mission_id'):
        return jsonify({'error': '缺少必要參數'}), 400

    user_id = data.get('user_id')
    mission_id = data.get('mission_id')
    
    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor1:
            cursor1.execute("""
                SELECT * FROM UserMissions
                WHERE mission_id = %s AND user_id = %s
            """, (mission_id, user_id,))
            result = cursor1.fetchone()
            conn.commit()

        if not result:
            return jsonify({'error': '該用戶並沒有此優惠券'}), 404

        if result['trigger_event'] == 'on_complete':
            return jsonify({'error': '該任務已完成'}), 400
        
        with conn.cursor(dictionary=True) as cursor2:
            cursor2.execute("""
                UPDATE UserMissions 
                SET trigger_event = %s, trigger_time = %s
                WHERE mission_id = %s AND user_id = %s
            """, ('on_complete', datetime.now(), mission_id, user_id))
            
            # 檢查是否有任何行被更新
            if cursor2.rowcount == 0:
                return jsonify({'error': '更新失敗，可能是資料不存在'}), 404
            
            # 檢查是否所有任務都已完成
            cursor2.execute("""
                SELECT COUNT(*) as count
                FROM UserMissions
                WHERE user_id = %s AND trigger_event = 'on_complete'
            """, (user_id,))
            count_result = cursor2.fetchone()

            if count_result['count'] == 6:
                # 呼叫發送特殊優惠券的API
                special_coupon_url = "http://mission-service:5003/coupons/special"
                
                try:
                    response = requests.post(
                        special_coupon_url,
                        json={"user_id": user_id},
                        headers={'Content-Type': 'application/json'}
                    )

                    if response.status_code != 200:
                        print(f"🚨 發送特殊優惠券失敗: {response.text}")
                        raise Exception("發送特殊優惠券失敗")
                        
                except requests.exceptions.RequestException as e:
                    print(f"🚨 呼叫優惠券服務失敗: {str(e)}")
                    raise Exception("呼叫優惠券服務失敗")
                
            conn.commit()
            return jsonify({'message': '任務完成狀態已更新', 'affected_rows': cursor2.rowcount})
    
    except Exception as e:
        print("🚨 發生錯誤:", e)
        return jsonify({'error': '伺服器錯誤', 'detail': str(e)}), 500

    finally:
        conn.close()

# 發送特殊優惠券的API
@app.route('/coupons/special', methods=['POST'])
def send_special_coupon():
    data = request.get_json()

    if not data or not data.get('user_id'):
        return jsonify({'error': '缺少必要參數'}), 400

    user_id = data.get('user_id')
    coupon_id = 6

    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute("""
                INSERT INTO UserCoupons (user_id, coupon_id, status)
                VALUES (%s, %s, 'unused')
            """, (user_id, coupon_id))
            conn.commit()
            return jsonify({'message': '特殊優惠券已發送', 'user_id': user_id, 'coupon_id': coupon_id})

    except Exception as e:
        print("🚨 發生錯誤:", e)
        return jsonify({'error': '伺服器錯誤', 'detail': str(e)}), 500

    finally:
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003)


