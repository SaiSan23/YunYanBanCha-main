// 天氣icon
function getWeatherIcon(description) {
    if (description.includes('雨')) return '<i class="bi bi-cloud-rain-fill text-primary"></i>';
    if (description.includes('晴')) return '<i class="bi bi-sun-fill text-warning"></i>';
    if (description.includes('雲')) return '<i class="bi bi-cloud-fill text-secondary"></i>';
    return '<i class="bi bi-question-circle"></i>';
}

// 獲取天氣數據的函數
function fetchWeather(location = '鹿谷鄉') {
    fetch(`http://localhost:5001/api/weather?location=${encodeURIComponent(location)}`)
        .then(response => response.json())
        .then(data => {
            // 更新天氣資訊
            document.getElementById('locationName').innerText = data.location || '未知地區';
            // document.getElementById('weatherDescription').innerText = data.weather?.description || '無資料';
            // document.getElementById('temperature').innerText = data.weather?.temperature || 'N/A';
            // document.getElementById('rainProb').innerText = data.weather?.rainProb || 'N/A';
            // document.getElementById('uvIndex').innerText = data.weather?.uvIndex || 'N/A';
            const description = data.weather?.description || '無資料';
            const temp = data.weather?.temperature || 'N/A';
            const rainProb = data.weather?.rainProb || 'N/A';
            const uv = data.weather?.uvIndex || 'N/A';

            // 🌤️ 天氣圖示判斷
            let weatherIcon = '<i class="bi bi-question-circle"></i>';
            if (description.includes('晴')) weatherIcon = '<i class="bi bi-sun-fill text-warning"></i>';
            else if (description.includes('雨')) weatherIcon = '<i class="bi bi-cloud-rain-fill text-primary"></i>';
            else if (description.includes('雲')) weatherIcon = '<i class="bi bi-cloud-fill text-secondary"></i>';

            // 🌡️ 溫度色彩（抓出第一個數字來判斷色調）
            let tempColor = '#333';
            const matchTemp = temp.match(/\d+/g);  // 支援範圍寫法 27–30
            const numericTemp = matchTemp ? parseInt(matchTemp[0]) : null;
            if (numericTemp >= 30) tempColor = '#e63946';
            else if (numericTemp <= 20) tempColor = '#3a85ff';

            // 🌞 紫外線建議
            let uvTip = '';
            const uvVal = parseInt(uv);
            if (!isNaN(uvVal)) {
                if (uvVal >= 7) uvTip = '⚠️ 高指數，注意防曬';
                else if (uvVal >= 5) uvTip = '🧴 建議擦防曬';
            }

            // ✨ 更新畫面
            document.getElementById('weatherDescription').innerHTML = `${weatherIcon} ${description}`;
            document.getElementById('temperature').innerHTML = `<span style="color: ${tempColor}; font-weight: bold;">${temp}</span>`;
            document.getElementById('rainProb').innerHTML = `${rainProb}`;
            document.getElementById('uvIndex').innerHTML = `${uv}&nbsp;&nbsp;${uvTip}`;
            
            // 更新預報資訊
            const forecastContainerTop3 = document.getElementById('forecastContainerTop3');
            forecastContainerTop3.innerHTML = '';
            const forecastContainerOther = document.getElementById('forecastContainerOther');
            forecastContainerOther.innerHTML = '';
            
            if (data.forecast && data.forecast.length > 0) {
                data.forecast.forEach((forecast, index) => {
                    const questionNumber = index + 1;
                    const forecastItem = document.createElement('div');
                    forecastItem.className = 'forecast-item';
                    
                    // 格式化時間
                    const forecastDate = new Date(forecast.time);
                    const dateStr = `${forecastDate.getMonth()+1}/${forecastDate.getDate()}`;
                    
                    const icon = getWeatherIcon(forecast.description);
                    const tempClass = forecast.temperature >= 28 ? 'temp-hot' : 'temp-cold';
                    // 建立基本內容
                    let forecastHTML = `
                        <div class="forecast-date">${dateStr}</div>
                        <div class="forecast-details">
                            <div>${icon} ${forecast.description}</div>
                            <div class="${tempClass}">${forecast.temperature}°C</div>
                    `;
                    
                    // 只有在有降雨機率數據且不是 '-' 或 'undefined' 時才顯示
                    if (forecast.rainProb && forecast.rainProb !== '-' && forecast.rainProb !== 'undefined') {
                        forecastHTML += `<div>降雨機率: ${forecast.rainProb}%</div>`;
                    }
                    
                    // 只有在有紫外線指數數據且不是 'undefined' 時才顯示
                    if (forecast.uvIndex && forecast.uvIndex !== 'undefined') {
                        forecastHTML += `<div>紫外線指數: ${forecast.uvIndex}</div>`;
                    }
                    
                    // 關閉 div 標籤
                    forecastHTML += `</div>`;
                    
                    forecastItem.innerHTML = forecastHTML;
                    // 根據數量決定顯示位置
                    const forecastContainer = questionNumber <= 3 ? forecastContainerTop3 : forecastContainerOther;
                    forecastContainer.appendChild(forecastItem);
                });
            } else {
                forecastContainerTop3.innerHTML = '<div>無預報資料</div>';
                forecastContainerOther.style.display = 'none';
            }
        })
        .catch(error => {
            console.error('獲取天氣數據失敗:', error);
        });
}

// 獲取空氣品質數據的函數
function fetchAirQuality(location = '鹿谷鄉') {
    fetch(`http://localhost:5001/api/air-quality?location=${encodeURIComponent(location)}`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('aqiLocation').innerText = data.location || '未知地區';
            document.getElementById('aqiValue').innerText = data.aqi || 'N/A';
            document.getElementById('aqiStatus').innerText = data.status || '無資料';
            document.getElementById('pm25Value').innerText = data.pm25 || 'N/A';
            document.getElementById('pm10Value').innerText = data.pm10 || 'N/A';
            document.getElementById('publishTime').innerText = data.publishtime || '無資料';
            // ✅ 根據 AQI 數值套用 class
            const aqiBox = document.querySelector('.aqi-status');
            if (aqiBox) {
                aqiBox.classList.remove('good', 'moderate', 'unhealthy');

                const aqiValue = parseInt(data.aqi, 10);
                if (!isNaN(aqiValue)) {
                    if (aqiValue <= 50) {
                        aqiBox.classList.add('good');
                    } else if (aqiValue <= 100) {
                        aqiBox.classList.add('moderate');
                    } else {
                        aqiBox.classList.add('unhealthy');
                    }
                }
            }
        })
        .catch(error => {
            console.error('獲取空氣品質數據失敗:', error);
        });
}

// 切換地區的函數
function changeLocation(location) {
    fetchWeather(location);
    fetchAirQuality(location);
    checkLocationText(location);
    // 儲存使用者選擇的地區
    localStorage.setItem('selectedLocation', location);
}

function checkLocationText(location) {
    // 檢查 locationSelector 是否存在，並且其值是否與當前 location 相同
    const locationSelector = document.getElementById('locationSelector');
    if (locationSelector && locationSelector.value != location) {
        locationSelector.value = localStorage.getItem('selectedLocation') || '鹿谷鄉';
    }
}