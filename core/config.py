import os

SECRET_KEY = os.getenv("SECRET_KEY", "chave_secreta_super_forte_delivery_2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
UPLOAD_DIR = os.path.join("static", "uploads")