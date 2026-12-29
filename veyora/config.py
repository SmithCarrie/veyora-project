"""Environment-specific configuration for Veyora."""

import os


class Config:
    """Base configuration shared by all environments."""

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_LIFETIME_MINUTES = 30

    @staticmethod
    def database_url():
        return os.getenv("DATABASE_URL")

    @staticmethod
    def jwt_secret():
        return os.getenv("JWT_SECRET")


class DevelopmentConfig(Config):
    """Development environment configuration."""

    DEBUG = True
    TESTING = False
    CONFIG_NAME = "development"


class TestingConfig(Config):
    """Testing environment configuration."""

    DEBUG = False
    TESTING = True
    CONFIG_NAME = "testing"


class ProductionConfig(Config):
    """Production environment configuration."""

    DEBUG = False
    TESTING = False
    CONFIG_NAME = "production"


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
