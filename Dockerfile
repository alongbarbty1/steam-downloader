FROM python:3.11-slim

RUN apt update && apt install -y ffmpeg

WORKDIR /app
COPY app.py .

RUN pip install flask yt-dlp

EXPOSE 8080
CMD ["python","app.py"]
