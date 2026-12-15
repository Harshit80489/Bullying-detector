# Hugging Face Spaces (Docker SDK) / Render / Railway — sab pe chalega
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py preprocess.py model.joblib ./
COPY templates ./templates
ENV PORT=7860
EXPOSE 7860
CMD gunicorn -b 0.0.0.0:${PORT} -w 2 app:app
