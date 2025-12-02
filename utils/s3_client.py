import boto3
import os
from datetime import datetime
from botocore.exceptions import BotoCoreError, ClientError

class S3Client:
    def __init__(self):
        """Initialize S3 client with credentials from environment variables"""
        self.aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
        self.aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        self.bucket_name = os.getenv('AWS_S3_BUCKET')
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        
        if all([self.aws_access_key, self.aws_secret_key, self.bucket_name]):
            self.client = boto3.client(
                's3',
                aws_access_key_id=self.aws_access_key,
                aws_secret_access_key=self.aws_secret_key,
                region_name=self.region
            )
        else:
            raise ValueError("AWS credentials or bucket name not found in environment variables")
    
    def upload_file(self, file_path, file_name, metadata=None):
        """Upload file to S3 with metadata"""
        try:
            if metadata is None:
                metadata = {}
                
            # Convert all metadata values to strings
            metadata = {k: str(v) for k, v in metadata.items()}
            
            # Add timestamp to metadata
            metadata['upload_timestamp'] = datetime.now().isoformat()
            
            # Upload file to S3
            self.client.upload_file(
                file_path,
                self.bucket_name,
                file_name,
                ExtraArgs={
                    'Metadata': metadata,
                    'ACL': 'private'  # Ensure private access
                }
            )
            
            # Generate presigned URL for temporary access
            url = self.client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': file_name
                },
                ExpiresIn=604800  # URL expires in 7 days
            )
            
            return {
                'file_id': f"{self.bucket_name}/{file_name}",
                'web_link': url,
                'properties': metadata
            }
            
        except (BotoCoreError, ClientError) as e:
            raise Exception(f"Failed to upload file to S3: {str(e)}")
    
    def delete_file(self, file_name):
        """Delete file from S3"""
        try:
            self.client.delete_object(
                Bucket=self.bucket_name,
                Key=file_name
            )
        except (BotoCoreError, ClientError) as e:
            raise Exception(f"Failed to delete file from S3: {str(e)}")