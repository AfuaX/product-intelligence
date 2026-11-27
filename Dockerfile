FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip check && python -c "import numpy, pyarrow, psycopg, pandas; pyarrow.array([1,2])"
COPY . .
