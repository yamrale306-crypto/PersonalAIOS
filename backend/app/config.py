"""Personal AI OS - Configuration"""

import os
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Keys
    nvidia_api_key: str = Field(
        default="", 
        env="NVIDIA_API_KEY",
        description="NVIDIA API key for Nemotron model access"
    )
    
    # Model configuration
    primary_model: str = Field(
        default="nvidia/nemotron-3.5-lightning-30b-a3b",
        description="Primary AI model to use"
    )
    fallback_model: str = Field(
        default="qwen2.5:3b",
        description="Local Ollama fallback model"
    )
    
    # Base URLs
    nvidia_base_url: str = Field(
        default="https://integrate.api.nvidia.com/v1",
        description="NVIDIA API base URL"
    )
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama local model server URL"
    )
    
    # Server configuration
    host: str = Field(default="127.0.0.1", description="Backend host binding")
    port: int = Field(default=8000, description="Backend port")
    debug: bool = Field(default=False, description="Debug mode")
    
    # Device configuration
    esp32_port: str = Field(default="/dev/ttyUSB0", description="ESP32 serial port")
    esp32_baudrate: int = Field(default=115200, description="ESP32 baud rate")
    oppo_adb_transport: str = Field(default="usb", description="OPPO ADB transport")
    
    # Security
    csrf_secrets: str = Field(default="change-this-secret", description="CSRF secret key")
    
    class Config:
        env_file = ".env"


# Global settings instance
settings = Settings()

# Derived settings
PRIMARY_MODEL = settings.primary_model
FALLBACK_MODEL = settings.fallback_model
NVIDIA_BASE_URL = settings.nvidia_base_url
OLLAMA_BASE_URL = settings.ollama_base_url
ESP32_PORT = settings.esp32_port
ESP32_BAUDRATE = settings.esp32_baudrate