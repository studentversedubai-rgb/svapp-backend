"""
Configuration Management

Loads environment variables and provides application settings.
Uses Pydantic Settings for type-safe configuration.

NO BUSINESS LOGIC - Structure only
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List, Optional



class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    
    # ================================
    # APPLICATION
    # ================================
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    API_VERSION: str = "v1"
    PORT: int = 8000
    
    # ================================
    # AZURE POSTGRESQL
    # ================================
    DATABASE_URL: str

    # ================================
    # AZURE BLOB STORAGE
    # ================================
    AZURE_STORAGE_ACCOUNT_NAME: str = ""
    AZURE_STORAGE_ACCOUNT_KEY: str = ""
    AZURE_STORAGE_CONTAINER_BASE_URL: str = ""
    VERIFICATION_BUCKET_NAME: str = "user-verification-documents"
    PROFILE_IMAGE_BUCKET_NAME: str = "user-profile-images"

    # ================================
    # JWT
    # ================================
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = "HS256"

    @property
    def jwt_secret_key(self) -> str:
        """Returns JWT_SECRET"""
        return self.JWT_SECRET

    
    # ================================
    # REDIS
    # ================================
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: str = ""
    REDIS_DB: int = 0
    
    # ================================
    # RATE LIMITING
    # ================================
    RATE_LIMIT_ENABLED: bool = True
    # General per-identity budget. One app screen fans out to 5-6 endpoints,
    # so this has to absorb bursts.
    RATE_LIMIT_PER_MINUTE: int = 300
    RATE_LIMIT_AUTH_PER_MIN: int = 10
    RATE_LIMIT_PAYMENT_PER_MIN: int = 20
    # Trusted proxies that append to X-Forwarded-For; the real client is the
    # Nth entry from the right.
    RATE_LIMIT_PROXY_HOPS: int = 1
    MAX_UPLOAD_SIZE_BYTES: int = 26214400
    VERIFICATION_FILE_MAX_BYTES: int = 10485760
    
    # ================================
    # EMAIL VALIDATION
    # ================================
    ALLOWED_EMAIL_DOMAINS: str = "student.university.edu"
    
    @property
    def allowed_email_domains_list(self) -> List[str]:
        """Parse comma-separated domains into list"""
        return [domain.strip() for domain in self.ALLOWED_EMAIL_DOMAINS.split(",")]
    
    # ================================
    # FEATURE FLAGS
    # ================================
    FEATURE_SV_PAY_ENABLED: bool = False
    FEATURE_SV_ORBIT_ENABLED: bool = True
    FEATURE_ANALYTICS_ENABLED: bool = True
    
    # ================================
    # EMAIL SERVICE (RESEND)
    # ================================
    RESEND_API_KEY: str = ""
    RESEND_FROM: str = "auth@loginotp.studentverse.app"
    POSTMARK_API_KEY: str = ""
    REVIEW_FROM_ADDRESS: str = "register@studentverse.app"
    EXPO_ACCESS_TOKEN: str = ""

    # Apple Wallet pass signing credentials (server-side only)
    APPLE_WALLET_PASS_TYPE_ID: str = ""
    APPLE_WALLET_TEAM_ID: str = ""
    APPLE_WALLET_SIGNING_P12_BASE64: str = ""
    APPLE_WALLET_SIGNING_P12_PASSWORD: str = ""
    APPLE_WALLET_WWDR_CERT_BASE64: str = ""
    
    # ================================
    # SV ORBIT
    # ================================
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "google/gemini-2.0-flash-001"
    ORBIT_MAX_RESULTS: int = 10
    AI_SIGNUP_URL: str = "https://sv-orbit-ai-signup-production.up.railway.app"
    
    # Rate limiting for Orbit chat
    DAILY_CHAT_LIMIT: int = 150  # Max chat requests per 24 hours
    VELOCITY_LIMIT: int = 10  # Max requests per minute
    VELOCITY_WINDOW: int = 60  # Velocity window in seconds
    
    # ================================
    # SV PAY
    # ================================
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""

    # ================================
    # INTERNAL ADMIN API
    # ================================
    ADMIN_API_TOKEN: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """
    Get application settings using LRU cache for performance.
    Settings are loaded only once on first call.
    """
    return Settings()

settings = get_settings()
