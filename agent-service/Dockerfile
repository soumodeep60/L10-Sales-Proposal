FROM python:3.12-slim
WORKDIR /repo/agent-service
COPY agent-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY config /repo/config
COPY projects /repo/projects
COPY agent-service/app ./app
EXPOSE 8001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
