# 使用 Python 3.8 slim 作為基礎映像
FROM python:3.8-slim

# 設置工作目錄
WORKDIR /app

# 複製 requirements.txt 並安裝依賴
COPY requirements.txt .
RUN pip install -r requirements.txt

# 複製應用程式程式碼
COPY app.py .

# 設置容器啟動時運行的命令
CMD ["python", "app.py"]
