# 雲雁伴茶 (YunYanBanCha)

**雲雁伴茶** 是一個結合在地觀光與茶文化的互動式網頁應用程式。本專案採用 **微服務 (Microservices)** 架構設計，並透過 Docker 容器化技術進行部署，整合了任務闖關、優惠券兌換、天氣預報與問卷調查等功能，旨在為使用者提供豐富的旅遊體驗。

![image1.png](readme-images/image1.png)
![image2.png](readme-images/image2.png)

## ✨ 核心功能 (Features)

* **🗺️ 任務闖關系統 (Mission System)**
    * 查看目前可進行的任務列表。
    * 支援圖片上傳功能，完成任務後可獲得獎勵。
* **🎟️ 優惠券錢包 (Coupon Wallet)**
    * **我的優惠券**：查看已獲得的優惠券。
    * **QR Code 兌換**：生成專屬 QR Code 供店家掃描核銷（如：南海茶道折扣）。
    * **特殊代碼**：支援輸入特定代碼領取優惠。
* **📝 問卷與測驗 (Survey & Quiz)**
    * 提供互動式測驗（如：茶文化知識問答）。
    * 支援匿名填寫或登入後填寫，資料可暫存與整合。
* **🌦️ 在地天氣預報 (Local Weather)**
    * 整合氣象資訊，提供特定地區（鹿谷鄉、魚池鄉、國姓鄉）的即時天氣。
    * 顯示溫度、降雨機率、紫外線指數及空氣品質 (AQI/PM2.5)。
* **👤 會員系統 (User System)**
    * 完整的註冊與登入流程（整合 JWT 驗證）。
    * 個人檔案頁面，管理個人資料與成就。

## 🛠️ 系統架構 (Architecture)

本專案採用前後端分離與微服務架構，所有服務皆容器化管理：

### 微服務組件
* **Frontend (Web)**: 使用 Nginx 託管靜態網頁 (HTML/CSS/JS)，作為使用者入口。
* **API Gateway**: 統一的 API 入口 (Port 5001)，負責路由請求至後端各個微服務。
* **Auth Service**: 負責用戶認證、JWT Token 簽發與管理。
* **Mission Service**: 處理任務邏輯、進度追蹤與圖片上傳 (Port 5003)。
* **Coupon Service**: 管理優惠券發放、兌換與核銷 (Port 5005)。
* **Survey Service**: 處理問卷內容與回應資料 (Port 5002)。
* **Other Service**: 處理其他通用業務邏輯。
* **Database**: MySQL 8.0，作為所有微服務的資料儲存中心。

### 技術棧 (Tech Stack)
* **前端**: HTML5, CSS3, JavaScript (原生), Bootstrap Icons, SweetAlert2
* **後端**: Python 3.8, Flask, Flask-CORS
* **資料庫**: MySQL 8.0 (支援 ARM64/x86)
* **DevOps**: Docker, Docker Compose

## 🚀 快速開始 (Getting Started)

### 1. 環境需求
請確保您的電腦已安裝以下軟體：
* [Docker](https://www.docker.com/)
* [Docker Compose](https://docs.docker.com/compose/)

### 2. 啟動專案
在專案根目錄下執行以下指令，即可一鍵啟動所有服務：

```bash
# 啟動並在背景執行
docker compose up -d
```
注意：首次啟動時，seeder 服務會自動執行，將初始資料（如預設任務、茶種資料）寫入資料庫。

### 3. 訪問應用程式
服務啟動後，請開啟瀏覽器訪問：
* **前台首頁**: [http://localhost:8080](http://localhost:8080)

### 4. 停止與移除
```bash
# 停止服務
docker compose stop

# 停止並移除所有容器與網路
docker compose down

# (選用) 移除包含資料庫數據的 Volume
docker compose down -v
```

## 📂 專案結構 (Project Structure)
```
YunYanBanCha/
├── docker-compose.yml      # Docker Compose 設定檔，定義所有微服務
├── web/                    # 前端靜態資源 (HTML/CSS/JS/Images)
│   ├── index.html          # 首頁
│   ├── js/                 # JavaScript 邏輯 (api, auth, popup...)
│   ├── style/              # CSS 樣式表
│   └── images/             # 圖片素材
├── services/               # 後端微服務源碼
│   ├── api-gateway/        # API 網關
│   ├── auth-service/       # 認證服務
│   ├── mission-service/    # 任務服務
│   ├── coupon-service/     # 優惠券服務
│   ├── survey-service/     # 問卷服務
│   └── other-service/      # 其他服務
├── sql-init/               # 資料庫初始化 SQL 腳本
└── seed/                   # 資料庫種子資料 (Seeder) Python 腳本
```

## ⚙️ 環境變數與設定 (Configuration)

各服務的環境變數已在 docker-compose.yml 中預設配置，主要包含：

* **DB_HOST**: 資料庫主機 (預設為 db)

* **DB_USER / DB_PASSWORD**: 資料庫帳密 (預設為 root / example)

* **JWT_SECRET_KEY**: JWT 加密金鑰 (生產環境請務必修改)

若需修改資料庫連線資訊，請同步修改 docker-compose.yml 中的 environment 區塊。