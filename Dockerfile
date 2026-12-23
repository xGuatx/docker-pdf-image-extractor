FROM python:3.13-slim
WORKDIR /app 
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY pdfto3image.py /app/
ENV PYTHONUNBUFFERED=1
CMD ["python", "pdfto3image.py"]
