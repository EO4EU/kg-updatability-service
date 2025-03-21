FROM python:3.12.12-trixie

WORKDIR /app

# Install dependencies for Chrome and Selenium 
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    unzip \
    gnupg \
    && apt-get remove -y imagemagick-7-common \
    && rm -rf /var/lib/apt/lists/*

# Add Google Chrome repository and install Chrome
RUN mkdir -p /etc/apt/keyrings \
    && wget -q -O /etc/apt/keyrings/google-chrome.gpg https://dl.google.com/linux/linux_signing_key.pub \
    && echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" | tee /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV KG_S3_SecretKey=secretkey
ENV KG_S3_AccessKey=accessKey
ENV KG_S3_BucketName="bucketName"
ENV KG_S3_Endpoint="endpoint"
ENV KG_S3_ForcePathStyle="true"
ENV KG_DEV_MODE="false"


EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
