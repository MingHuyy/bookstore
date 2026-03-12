FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8010

# Chạy consumer ở background, sau đó khởi động web server
CMD ["sh", "-c", "python manage.py migrate && python manage.py consume_events & python manage.py runserver 0.0.0.0:8010"]
