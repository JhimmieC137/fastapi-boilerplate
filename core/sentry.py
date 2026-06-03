"""
Sentry initialization and configuration for error tracking and performance monitoring
"""
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.httpx import HttpxIntegration

from core.config import settings


def init_sentry():
    """
    Initialize Sentry with optimized configuration
    
    Features:
    - Error tracking
    - Performance monitoring  
    - Request tracing
    - Database query tracking
    - Custom context (user info, request details)
    """
    if not settings.SENTRY_DSN:
        print("Sentry DSN not configured. Skipping Sentry initialization.")
        return
    
    # Check for common placeholder values to avoid crashes
    if "project-id" in settings.SENTRY_DSN or "your-sentry-dsn" in settings.SENTRY_DSN:
        print(settings.SENTRY_DSN)
        print("Sentry DSN appears to be a placeholder. Skipping Sentry initialization.")
        return

    try:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.SENTRY_ENVIRONMENT,
            release=settings.SENTRY_RELEASE,
            
            # Performance Monitoring
            enable_tracing=settings.SENTRY_ENABLE_TRACING,
            traces_sample_rate=settings.SENTRY_TRACES_SAMPLE_RATE,
            profiles_sample_rate=settings.SENTRY_PROFILES_SAMPLE_RATE,
            
            # Privacy Settings
            send_default_pii=settings.SENTRY_SEND_DEFAULT_PII,
            
            # Integrations
            integrations=[
                FastApiIntegration(
                    transaction_style="endpoint",  # Group by endpoint, not URL
                    failed_request_status_codes=[400, range(500, 599)]
                ),
                SqlalchemyIntegration(),
                RedisIntegration(),
                HttpxIntegration(),
            ],
            
            # Error Filtering
            before_send=before_send_filter,
            
            # Additional Options
            max_breadcrumbs=50,  # Capture last 50 breadcrumbs
            attach_stacktrace=True,  # Always capture stack traces
            debug=settings.DEBUG,  # Enable debug mode in development
        )
        print(f"Sentry initialized for environment: {settings.SENTRY_ENVIRONMENT}")
    except Exception as e:
        print(f"Failed to initialize Sentry: {e}")
        print("Continuing application startup without Sentry.")


def before_send_filter(event, hint):
    """
    Filter events before sending to Sentry
    
    Use this to:
    - Exclude certain error types
    - Add custom context
    - Redact sensitive information
    """
    # Skip certain exceptions
    if 'exc_info' in hint:
        exc_type, exc_value, tb = hint['exc_info']
        
        # Don't send HTTPExceptions with 4xx status codes (client errors)
        if exc_type.__name__ == 'HTTPException':
            if hasattr(exc_value, 'status_code') and 400 <= exc_value.status_code < 500:
                return None  # Don't send to Sentry
    
    # Redact sensitive data from request body
    if 'request' in event and 'data' in event['request']:
        sensitive_fields = ['password', 'secret_key', 'api_key', 'token']
        for field in sensitive_fields:
            if field in event['request']['data']:
                event['request']['data'][field] = '[REDACTED]'
    
    return event


def set_user_context(user):
    """
    Set user context for better error tracking
    
    Args:
        user: User object with id, email, role
    """
    if user:
        sentry_sdk.set_user({
            "id": str(user.id),
            "email": user.email,
            "role": user.role.value if hasattr(user.role, 'value') else user.role
        })


def set_transaction_context(transaction_name: str, **kwargs):
    """
    Set custom transaction context
    
    Args:
        transaction_name: Name of the transaction
        **kwargs: Additional custom context
    """
    with sentry_sdk.configure_scope() as scope:
        scope.set_transaction_name(transaction_name)
        for key, value in kwargs.items():
            scope.set_context(key, value)


def capture_message(message: str, level: str = "info"):
    """
    Capture custom message in Sentry
    
    Args:
        message: Message to capture
        level: Severity level (debug, info, warning, error, fatal)
    """
    sentry_sdk.capture_message(message, level=level)


def capture_exception(exception: Exception, **context):
    """
    Manually capture exception with custom context
    
    Args:
        exception: Exception to capture
        **context: Additional context dictionary
    """
    with sentry_sdk.push_scope() as scope:
        for key, value in context.items():
            scope.set_extra(key, value)
        sentry_sdk.capture_exception(exception)
