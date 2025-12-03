from flask import Flask, jsonify, request
import mysql.connector
import requests
import json

app = Flask(__name__)

# 中央氣象局 API 金鑰
CWB_API_KEY = "CWA-5065A144-BF54-416E-A056-A9CEADD71058"
# 環保署 API 金鑰
EPA_API_KEY = "b8c36ac3-8211-49b3-8a8c-d3affd7adbc2"

@app.route('/weather')
def get_weather():
    # 獲取請求參數中的鄉鎮名稱，預設為鹿谷鄉
    location = request.args.get('location', '鹿谷鄉')
    
    # 中央氣象局鄉鎮天氣預報 API - F-D0047-023 資料集（逐12小時天氣預報）
    url = f"https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-D0047-023?Authorization={CWB_API_KEY}&locationName=南投縣&elementName=最高溫度,最低溫度,天氣現象,天氣預報綜合描述,12小時降雨機率,紫外線指數"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        # 從回應中篩選出指定鄉鎮的資料
        weather_data = {
            'location': location,
            'weather': {},
            'forecast': []
        }
        
        if data.get('success') == 'true':
            locations = data.get('records', {}).get('Locations', [{}])[0].get('Location', [])
            
            # 尋找指定鄉鎮的資料
            target_location = None
            for loc in locations:
                if loc.get('LocationName') == location:
                    target_location = loc
                    break
            
            # 如果找不到指定鄉鎮，使用南投市的資料作為替代
            if not target_location:
                for loc in locations:
                    if loc.get('LocationName') == '南投市':
                        target_location = loc
                        break
            
            if target_location:
                weather_elements = target_location.get('WeatherElement', [])
                
                # 處理當前天氣資訊
                wx_element = next((e for e in weather_elements if e.get('ElementName') == '天氣現象'), None)
                wx_description = next((e for e in weather_elements if e.get('ElementName') == '天氣預報綜合描述'), None)
                max_temp = next((e for e in weather_elements if e.get('ElementName') == '最高溫度'), None)
                min_temp = next((e for e in weather_elements if e.get('ElementName') == '最低溫度'), None)
                rain_prob = next((e for e in weather_elements if e.get('ElementName') == '12小時降雨機率'), None)
                uv_index = next((e for e in weather_elements if e.get('ElementName') == '紫外線指數'), None)
                
                # 設置當前天氣
                if wx_element and wx_element.get('Time') and len(wx_element.get('Time')) > 0:
                    current_wx = wx_element.get('Time')[0]
                    weather_data['weather']['description'] = current_wx.get('ElementValue', [{}])[0].get('Weather', '無資料')
                    weather_data['weather']['time'] = current_wx.get('StartTime')
                
                if max_temp and max_temp.get('Time') and len(max_temp.get('Time')) > 0:
                    current_max_temp = max_temp.get('Time')[0]
                    max_temp_value = current_max_temp.get('ElementValue', [{}])[0].get('MaxTemperature', 'N/A')
                    
                    if min_temp and min_temp.get('Time') and len(min_temp.get('Time')) > 0:
                        current_min_temp = min_temp.get('Time')[0]
                        min_temp_value = current_min_temp.get('ElementValue', [{}])[0].get('MinTemperature', 'N/A')
                        weather_data['weather']['temperature'] = f"{min_temp_value}~{max_temp_value}"
                    else:
                        weather_data['weather']['temperature'] = max_temp_value
                
                if rain_prob and rain_prob.get('Time') and len(rain_prob.get('Time')) > 0:
                    current_rain_prob = rain_prob.get('Time')[0]
                    weather_data['weather']['rainProb'] = current_rain_prob.get('ElementValue', [{}])[0].get('ProbabilityOfPrecipitation', 'N/A')

                if uv_index and uv_index.get('Time') and len(uv_index.get('Time')) > 0:
                    current_uv_index = uv_index.get('Time')[0]
                    uv_data = current_uv_index.get('ElementValue', [{}])[0]
                    weather_data['weather']['uvIndex'] = f"{uv_data.get('UVIndex', 'N/A')}-{uv_data.get('UVExposureLevel', 'N/A')}"

                # 處理未來預報
                forecast_days = min(7, len(wx_element.get('Time', [])) // 2)  # 最多7天，每天2筆資料（白天和晚上）
                
                for i in range(1, forecast_days + 1):
                    day_index = i * 2 - 1  # 取白天的資料
                    
                    forecast = {
                        'time': wx_element.get('Time', [{}])[day_index].get('StartTime') if day_index < len(wx_element.get('Time', [])) else '',
                        'description': wx_element.get('Time', [{}])[day_index].get('ElementValue', [{}])[0].get('Weather', '無資料') if day_index < len(wx_element.get('Time', [])) else '無資料',
                    }
                    
                    # 添加最高溫度
                    if max_temp and day_index < len(max_temp.get('Time', [])):
                        forecast['maxTemp'] = max_temp.get('Time', [{}])[day_index].get('ElementValue', [{}])[0].get('MaxTemperature', 'N/A')
                    
                    # 添加最低溫度
                    if min_temp and day_index < len(min_temp.get('Time', [])):
                        forecast['minTemp'] = min_temp.get('Time', [{}])[day_index].get('ElementValue', [{}])[0].get('MinTemperature', 'N/A')
                        
                        # 設置溫度範圍
                        if 'maxTemp' in forecast:
                            forecast['temperature'] = f"{forecast.get('minTemp')}~{forecast.get('maxTemp')}"
                        else:
                            forecast['temperature'] = forecast.get('minTemp')
                    elif 'maxTemp' in forecast:
                        forecast['temperature'] = forecast.get('maxTemp')
                    
                    # 添加降雨機率
                    if rain_prob and day_index < len(rain_prob.get('Time', [])):
                        forecast['rainProb'] = rain_prob.get('Time', [{}])[day_index].get('ElementValue', [{}])[0].get('ProbabilityOfPrecipitation', 'N/A')
                    
                    # 添加紫外線指數
                    if uv_index and day_index < len(uv_index.get('Time', [])):
                        uv_data = uv_index.get('Time', [{}])[day_index].get('ElementValue', [{}])[0]
                        forecast['uvIndex'] = f"{uv_data.get('UVIndex', 'N/A')}-{uv_data.get('UVExposureLevel', 'N/A')}"

                    weather_data['forecast'].append(forecast)
        
        return jsonify(weather_data)
        
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/air-quality')
def get_air_quality():
    # 獲取請求參數中的鄉鎮名稱，預設為鹿谷鄉
    location = request.args.get('location', '鹿谷鄉')
    
    # 環保署空氣品質指標 API
    url = f"https://data.moenv.gov.tw/api/v2/aqx_p_432?offset=0&limit=1000&api_key={EPA_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        # 從回應中篩選出南投縣指定鄉鎮的資料
        air_quality_data = {}
        if 'records' in data:
            for record in data['records']:
                # 檢查是否為南投縣的測站，且名稱包含指定鄉鎮
                if '南投縣' in record.get('county', '') and location in record.get('sitename', ''):
                    air_quality_data = {
                        'location': record.get('sitename'),
                        'aqi': record.get('aqi'),
                        'status': record.get('status'),
                        'pm25': record.get('pm2.5'),
                        'pm10': record.get('pm10'),
                        'o3': record.get('o3'),
                        'co': record.get('co'),
                        'so2': record.get('so2'),
                        'no2': record.get('no2'),
                        'publishtime': record.get('publishtime')
                    }
                    break
        
        # 如果找不到完全匹配的測站，嘗試找南投縣的任何測站
        if not air_quality_data and 'records' in data:
            for record in data['records']:
                if '南投縣' in record.get('county', ''):
                    air_quality_data = {
                        'location': record.get('sitename'),
                        'aqi': record.get('aqi'),
                        'status': record.get('status'),
                        'pm25': record.get('pm2.5'),
                        'pm10': record.get('pm10'),
                        'o3': record.get('o3'),
                        'co': record.get('co'),
                        'so2': record.get('so2'),
                        'no2': record.get('no2'),
                        'publishtime': record.get('publishtime')
                    }
                    break
        
        return jsonify(air_quality_data)
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)