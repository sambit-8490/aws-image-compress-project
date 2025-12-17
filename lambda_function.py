import boto3
from PIL import Image
import io

# Initialize S3 client
s3 = boto3.client('s3')

# Destination bucket (resized images)
DEST_BUCKET = 'my-destination-bucket-dt'

# Max width / height (change if needed)
MAX_SIZE = (600, 600)

def lambda_handler(event, context):
    # Get source bucket and file key
    source_bucket = event['Records'][0]['s3']['bucket']['name']
    object_key = event['Records'][0]['s3']['object']['key']

    # Process only images
    if not object_key.lower().endswith(('.png', '.jpg', '.jpeg')):
        return

    # Download image from source bucket
    response = s3.get_object(Bucket=source_bucket, Key=object_key)
    image_data = response['Body'].read()

    # Open image
    image = Image.open(io.BytesIO(image_data))

    # Resize while keeping aspect ratio
    image.thumbnail(MAX_SIZE)

    # Output buffer
    buffer = io.BytesIO()

    # PNG → strong compression, keep transparency
    if image.format == "PNG":
        image.save(
            buffer,
            format="PNG",
            optimize=True,
            compress_level=9
        )

    # JPEG → optimized (no quality loss setting needed)
    else:
        image.save(
            buffer,
            format=image.format,
            optimize=True
        )

    buffer.seek(0)

    # Upload resized image to destination bucket (same filename)
    s3.put_object(
        Bucket=DEST_BUCKET,
        Key=object_key,
        Body=buffer,
        ContentType=response['ContentType']
    )

    print(f"SUCCESS: Resized image saved to {DEST_BUCKET}/{object_key}")
