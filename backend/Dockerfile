FROM python:3.12.14-slim

WORKDIR /app
# 手元のコンテナには、開発用のパッケージ（ruff など）も入れる。requirements-dev.txt が requirements.txt も読み込む
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . ./

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
