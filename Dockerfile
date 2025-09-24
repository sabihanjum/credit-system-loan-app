FROM python:3.10

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "credit_system.wsgi", "-b", "0.0.0.0:8000"]
