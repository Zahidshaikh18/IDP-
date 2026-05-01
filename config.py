import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    MONGO_URI = os.environ.get(
        "MONGO_URI",
        "mongodb+srv://shaikhzahid0mk4_db_user:P0MqT39GjsdiT1k0@idp.xsyia3d.mongodb.net/idp_portal?retryWrites=true&w=majority&connectTimeoutMS=5000&serverSelectionTimeoutMS=5000&tlsAllowInvalidCertificates=true"
    )
