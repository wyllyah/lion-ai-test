"""Lion AI backend package."""

from app.config import settings, validate_config

# Validate settings when importing the package.
validate_config()

__version__ = "0.1.0-alpha"
__author__ = "Lion AI Team"

__all__ = ["settings", "validate_config"]
