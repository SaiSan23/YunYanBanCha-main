from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import mysql.connector
import json
import os
import random  # 添加在文件頂部的import部分

app = Flask(__name__)     # ✅ 先定義 app
CORS(app)                 # ✅ 再啟用 CORS

app.json.ensure_ascii = False

# 資料庫連接
def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get('DB_HOST', 'db'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', 'example'),
        database=os.environ.get('DB_NAME', 'testdb'),
        charset='utf8mb4'  # 指定字符集為utf8mb4，支持完整的中文和表情符號
    )

# 獲取當前的問卷
@app.route('/questionnaire', methods=['GET'])
def get_current_questionnaire():
    # 取得當前月份（1-12）
    current_month = datetime.now().month
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # 查找對應月份的 category
        cursor.execute("""
            SELECT category_id FROM Category
            WHERE start_month <= %s AND end_month >= %s
            LIMIT 1
        """, (current_month, current_month))
        cat = cursor.fetchone()
        if not cat:
            return jsonify({'error': '找不到對應的問卷分類'}), 404
        category = cat['category_id']

        # 如果有指定分類ID，則查詢該分類的所有問卷
        cursor.execute("SELECT * FROM Questionnaires WHERE category_id = %s", (category,))
        questionnaires = cursor.fetchall()
        
        if not questionnaires:
            return jsonify({'error': '找不到问卷或任何题目'}), 404
          
        return jsonify({
            'status': 'success',
            "questionnaires": questionnaires
        }), 200
    
    except mysql.connector.Error as e:
        return jsonify({'error': str(e)}), 500
    
    finally:
        cursor.close()
        conn.close()

# 提交問卷
@app.route('/questionnaire/submit', methods=['POST'])
def submit_questionnaire():
    data = request.get_json()
    
    # 檢查必要欄位
    if not data or not data.get('score'):
        return jsonify({'error': '問卷缺少必要欄位'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # 準備問卷數據
        user_id = data.get('user_id')
        category_id = 1  # 默認分類ID
        score = data.get('score')
        
        # 根據分數查詢對應的茶型人格
        cursor.execute(
            "SELECT * FROM TeaPersonalityTypes WHERE min_score <= %s AND max_score >= %s",
            (score, score)
        )
        tea_type = cursor.fetchone()
        
        if not tea_type:
            return jsonify({'error': '無法確定茶型人格'}), 401
        
        tea_type_id = tea_type['tea_type_id']
        
        # 插入問卷數據到QuestionnaireResponses表
        cursor.execute(
            "INSERT INTO QuestionnaireResponses (user_id, category_id, tea_type_id, score) VALUES (%s, %s, %s, %s)",
            (user_id, category_id, tea_type_id, score)
        )
        conn.commit()
        
        # 查詢該茶型人格對應的任務
        cursor.execute(
            "SELECT mission_id FROM Missions WHERE tea_type_id = %s",
            (tea_type_id,)
        )
        missions = cursor.fetchall()
        
        # 如果有任務，隨機選取六個（如果不足六個則全選）
        selected_missions = []
        if missions:
            # 隨機選取最多6個任務
            selected_count = min(6, len(missions))
            selected_missions = random.sample(missions, selected_count)
            
            # 將選取的任務記錄到UserMissions表
            for mission in selected_missions:
                cursor.execute(
                    "INSERT INTO UserMissions (user_id, mission_id) VALUES (%s, %s)",
                    (user_id, mission['mission_id'])
                )
            conn.commit()
        
        # 返回茶型人格結果
        return jsonify({
            'message': '問卷提交成功',
            'survey_id': cursor.lastrowid,
            'tea_type': {
                'id': tea_type['tea_type_id'],
                'code': tea_type['code'],
                'name': tea_type['name'],
                'description': tea_type['description'],
                'image_url': tea_type['image_url']
            },
            'missions_assigned': len(selected_missions)
        }), 201
    
    except mysql.connector.Error as e:
        return jsonify({'error': str(e)}), 500
    
    finally:
        cursor.close()
        conn.close()

@app.route('/questionResponses/history/<int:user_id>', methods=['GET'])
def get_survey_history(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT Q.submitted_at, C.name as category_name, T.name, T.description, T.image_url
            FROM QuestionnaireResponses Q
            JOIN Category C ON Q.category_id = C.category_id
            JOIN TeaPersonalityTypes T ON Q.tea_type_id = T.tea_type_id
            WHERE Q.user_id = %s
            ORDER BY Q.submitted_at DESC
        """, (user_id,))
        
        history = cursor.fetchall()
        if not history:
            return jsonify({'error': '查無結果'}), 404
        
        return jsonify({
            'history': history
        }), 200

    except mysql.connector.Error as e:
        return jsonify({'error': str(e)}), 500

    finally:
        cursor.close()
        conn.close()

@app.route('/questionnaire/personality/<int:user_id>', methods=['GET'])
def get_personality(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT Q.submitted_at, T.tea_type_id, T.name, T.description, T.image_url
            FROM QuestionnaireResponses Q
            JOIN TeaPersonalityTypes T ON Q.tea_type_id = T.tea_type_id
            WHERE Q.user_id = %s
            ORDER BY Q.submitted_at DESC
            LIMIT 1
        """, (user_id,))
        
        tea_type = cursor.fetchone()
        if not tea_type:
            return jsonify({'error': '查無結果'}), 404
        
        return jsonify({
            'submitted_at': tea_type['submitted_at'],
            'tea_type': {
                'tea_type_id': tea_type['tea_type_id'],
                'name': tea_type['name'],
                'description': tea_type['description'],
                'image_url': tea_type['image_url']
        }}), 200

    except mysql.connector.Error as e:
        return jsonify({'error': str(e)}), 500

    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)