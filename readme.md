# 📸 Automatic Image Resizing in Amazon S3 using AWS Lambda (Python)

This project automatically **resizes images uploaded to an S3 bucket** using **AWS Lambda** and stores the resized images in another S3 bucket **without converting the image format**.

---

## 🏗 Architecture

```
S3 Source Bucket  →  AWS Lambda (Python + Pillow)  →  S3 Destination Bucket
```

---

## ✅ Features

- Automatic resize on upload
- PNG stays PNG (transparency preserved)
- JPEG stays JPEG
- Strong PNG compression
- Reduced storage & bandwidth cost
- Fully serverless

---

## 🧰 Tech Stack

- AWS S3
- AWS Lambda
- Python 3.12
- Pillow (PIL)
- IAM

---

## 📦 Prerequisites

- AWS Account
- Python 3.12 installed locally
- pip installed

---

## 🟢 Step 1: Create S3 Buckets

Create two buckets:

- **Source Bucket**: `my-source-bucket-dt`
- **Destination Bucket**: `my-destination-bucket-dt`

---

## 🟢 Step 2: Create IAM Role for Lambda

Attach the following policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": [
        "arn:aws:s3:::my-source-bucket-dt/*",
        "arn:aws:s3:::my-destination-bucket-dt/*"
      ]
    }
  ]
}
```

Role name: `lambda-s3-image-resize-role`

---

## 🟢 Step 3: Create Lambda Function

1. Go to **AWS Lambda → Create function**
2. Choose **Author from scratch**
3. Settings:
   - Function name: `image-resizer`
   - Runtime: **Python 3.12**
   - Architecture: **x86\_64**
4. Attach IAM role created above

---

## 🟢 Step 4: Add S3 Trigger

- Bucket: `my-source-bucket-dt`
- Event: `ObjectCreated (PUT)`

---

## 🟢 Step 5: Prepare Lambda Package

In your local machine or u can use ec2 instance also

```bash
mkdir lambda_package
cd lambda_package
pip install Pillow -t .
```

Create touch `lambda_function.py` with the following code:

```python
import boto3
from PIL import Image
import io

s3 = boto3.client('s3')
DEST_BUCKET = 'my-destination-bucket-dt'
MAX_SIZE = (600, 600)

def lambda_handler(event, context):
    source_bucket = event['Records'][0]['s3']['bucket']['name']
    object_key = event['Records'][0]['s3']['object']['key']

    if not object_key.lower().endswith(('.png', '.jpg', '.jpeg')):
        return

    response = s3.get_object(Bucket=source_bucket, Key=object_key)
    image_data = response['Body'].read()

    image = Image.open(io.BytesIO(image_data))
    image.thumbnail(MAX_SIZE)

    buffer = io.BytesIO()

    if image.format == "PNG":
        image.save(buffer, format="PNG", optimize=True, compress_level=9)
    else:
        image.save(buffer, format=image.format, optimize=True)

    buffer.seek(0)

    s3.put_object(
        Bucket=DEST_BUCKET,
        Key=object_key,
        Body=buffer,
        ContentType=response['ContentType']
    )
```

---

## 🟢 Step 6: Zip and Upload

```bash
zip -r9 ../lambda_package.zip .
```

Upload ZIP to Lambda and click **Deploy**.

## 🟢 Step 7: Upload ZIP to Lambda

1. Open Lambda function
2. Go to **Code**
3. Click **Upload from → .zip file**
4. Select `lambda_package.zip`
5. Click **Deploy**



## 🟢 Step 8: Test

Upload an image to **source s3 bucket**.

✅ Resized image appears automatically in **destination bucket**.

---

## 🎉 Done

You now have a fully working **automatic image resize pipeline using AWS Lambda and S3**.

