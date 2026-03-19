FROM python:3.11-slim

WORKDIR /app

COPY ./backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY ./backend /app/backend
COPY ./ml /app/ml

# Ensure the model is trained or exists before starting the app
# In a real CI/CD, this would be part of the build step
# RUN python /app/ml/train.py

EXPOSE 8000

ENV PYTHONPATH=/app

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
