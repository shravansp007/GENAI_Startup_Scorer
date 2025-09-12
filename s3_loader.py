import boto3
import pandas as pd
import config

def load_dataset_from_s3():
    s3_client = boto3.client(
        "s3",
        region_name=config.AWS_REGION,
        aws_access_key_id=config.AWS_ACCESS_KEY,
        aws_secret_access_key=config.AWS_SECRET_KEY
    )

    obj = s3_client.get_object(Bucket=config.AWS_BUCKET_NAME, Key=config.AWS_DATASET_KEY)
    df = pd.read_csv(obj["Body"])
    return df
