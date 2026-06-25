# app/core/cloud_storage.py
import cloudinary
import cloudinary.uploader
from app.core.config import settings

# Initialize Cloudinary with our settings
cloudinary.config(
  cloud_name = settings.CLOUDINARY_CLOUD_NAME,
  api_key = settings.CLOUDINARY_API_KEY,
  api_secret = settings.CLOUDINARY_API_SECRET,
  secure = True
)

def upload_image_to_cloud(file_bytes: bytes, folder: str = "book_covers") -> str:
    """Uploads an image to Cloudinary and returns the secure URL."""
    result = cloudinary.uploader.upload(file_bytes, folder=folder)
    return result.get("secure_url")