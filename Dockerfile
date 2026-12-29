FROM python:3.14-slim

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY src/ src/
USER 10001:10001
EXPOSE 5001
CMD ["python", "-m", "flask", "--app", "src.web.app", "run", "--host=0.0.0.0", "--port=5001"]
