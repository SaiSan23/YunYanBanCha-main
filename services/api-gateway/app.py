from flask import Flask, jsonify, request
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)  # 啟用跨域資源共享

# 服務地址
OTHER_SERVICE_URL = 'http://other-service:5000'
AUTH_SERVICE_URL = 'http://auth-service:5000'
SURVEY_SERVICE_URL = 'http://survey-service:5002'

# 註冊路由
@app.route('/api/auth/register', methods=['POST'])
def register():
    # 轉發請求到認證服務
    response = requests.post(f'{AUTH_SERVICE_URL}/register', json=request.get_json())
    return jsonify(response.json()), response.status_code

# 登入路由
@app.route('/api/auth/login', methods=['POST'])
def login():
    # 轉發請求到認證服務
    response = requests.post(f'{AUTH_SERVICE_URL}/login', json=request.get_json())
    return jsonify(response.json()), response.status_code

# 驗證令牌路由
@app.route('/api/auth/verify-token', methods=['POST'])
def verify_token():
    # 轉發請求到認證服務
    response = requests.post(f'{AUTH_SERVICE_URL}/verify-token', json=request.get_json())
    return jsonify(response.json()), response.status_code

# 獲取問卷題目路由
@app.route('/api/questionnaire', methods=['GET'])
def get_current_questionnaire():
    # 轉發請求到問卷服務
    response = requests.get(f'{SURVEY_SERVICE_URL}/questionnaire')
    return jsonify(response.json())

# 問卷提交路由
@app.route('/api/questionnaire/submit', methods=['POST'])
def submit_survey():
    # 獲取授權令牌
    auth_header = request.headers.get('Authorization')
    token = None
    user_info = None
    
    # 如果有授權令牌，驗證用戶身份
    if auth_header and auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
        # 驗證令牌
        verify_response = requests.post(
            f'{AUTH_SERVICE_URL}/verify-token',  # 修正這裡的URL變數
            json={'token': token}
        )
        
        if verify_response.status_code == 200:
            user_info = verify_response.json()
    
    # 獲取問卷數據
    survey_data = request.get_json()
    
    # 如果用戶已登入，將用戶信息添加到問卷數據中
    if user_info and user_info.get('valid'):
        survey_data['user_id'] = user_info.get('user_id')
        survey_data['username'] = user_info.get('username')
    
    # 轉發請求到問卷服務
    response = requests.post(
        f'{SURVEY_SERVICE_URL}/questionnaire/submit',
        json=survey_data
    )
    
    return jsonify(response.json()), response.status_code

# 獲取問卷紀錄路由
@app.route('/api/questionResponses/history/<int:user_id>', methods=['GET'])
def get_survey_history(user_id):
    # 轉發請求到問卷服務
    response = requests.get(f'{SURVEY_SERVICE_URL}/questionResponses/history/{user_id}')
    return jsonify(response.json())

# 天氣服務路由
@app.route('/api/weather')
def get_weather():
    # 獲取請求參數
    location = request.args.get('location', '鹿谷鄉')
    # 轉發請求到 other-service
    response = requests.get(f'{OTHER_SERVICE_URL}/weather?location={location}')
    return jsonify(response.json())

# 空氣品質服務路由
@app.route('/api/air-quality')
def get_air_quality():
    # 獲取請求參數
    location = request.args.get('location', '鹿谷鄉')
    # 轉發請求到 other-service
    response = requests.get(f'{OTHER_SERVICE_URL}/air-quality?location={location}')
    return jsonify(response.json())

# 更改密碼路由
@app.route('/api/auth/change-password', methods=['POST'])
def change_password():
    # 轉發請求到認證服務
    response = requests.post(f'{AUTH_SERVICE_URL}/change-password', json=request.get_json())
    return jsonify(response.json()), response.status_code

# 更新個人資料路由
@app.route('/api/auth/update-profile', methods=['POST'])
def update_profile():
    # 轉發請求到認證服務
    response = requests.post(f'{AUTH_SERVICE_URL}/update-profile', json=request.get_json())
    return jsonify(response.json()), response.status_code

# 刪除帳號路由
@app.route('/api/auth/delete-account', methods=['POST'])
def delete_account():
    # 轉發請求到認證服務
    response = requests.post(f'{AUTH_SERVICE_URL}/delete-account', json=request.get_json())
    return jsonify(response.json()), response.status_code

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)