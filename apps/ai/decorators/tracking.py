"""Reusable decorators for tracking all system interactions."""

import functools
import inspect
import time
import uuid
from typing import Any, Callable, Optional

from apps.ai.models.interaction import (
    InteractionLog,
    InteractionSource,
    InteractionType,
)
from apps.ai.services.interaction_service import InteractionService
from shared.logging import get_logger

logger = get_logger(__name__)


def _create_interaction_log(
    interaction_type: InteractionType,
    source: InteractionSource,
    tenant_id: str,
    input_data: dict[str, Any],
    output_data: dict[str, Any],
    duration_ms: float,
    success: bool,
    error_message: Optional[str] = None,
    session_id: Optional[str] = None,
    user_id: Optional[str] = None,
    context: Optional[dict[str, Any]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> InteractionLog:
    """Helper to create an InteractionLog."""
    return InteractionLog(
        interaction_id=str(uuid.uuid4()),
        tenant_id=tenant_id,
        session_id=session_id,
        user_id=user_id,
        interaction_type=interaction_type,
        source=source,
        input_data=input_data,
        output_data=output_data,
        context=context or {},
        duration_ms=duration_ms,
        success=success,
        error_message=error_message,
        metadata=metadata or {},
    )


def track_ai_interaction(
    interaction_type: InteractionType,
    source: InteractionSource = InteractionSource.AI,
    extract_tenant: Optional[Callable] = None,
    extract_session: Optional[Callable] = None,
    extract_user: Optional[Callable] = None,
):
    """
    Generic decorator to track any AI interaction.

    Args:
        interaction_type: Type of interaction to track
        source: Source of the interaction (USER, AI, SYSTEM)
        extract_tenant: Function to extract tenant_id from args/kwargs
        extract_session: Function to extract session_id from args/kwargs
        extract_user: Function to extract user_id from args/kwargs

    Example:
        @track_ai_interaction(
            interaction_type=InteractionType.FUNCTION_CALL,
            source=InteractionSource.SYSTEM,
            extract_tenant=lambda args, kwargs: kwargs.get('tenant_id')
        )
        async def my_function(tenant_id: str, data: dict):
            # Function implementation
            return result
    """

    def decorator(func: Callable):
        is_async = inspect.iscoroutinefunction(func)

        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            error_message = None
            result = None

            # Extract identifiers
            tenant_id = extract_tenant(args, kwargs) if extract_tenant else "default"
            session_id = extract_session(args, kwargs) if extract_session else None
            user_id = extract_user(args, kwargs) if extract_user else None

            # Capture input
            input_data = {
                "function": func.__name__,
                "args": [str(arg) for arg in args],
                "kwargs": {k: str(v) for k, v in kwargs.items()},
            }

            try:
                result = await func(*args, **kwargs)
                output_data = {"result": str(result)[:1000]}  # Limit size
            except Exception as e:
                success = False
                error_message = str(e)
                output_data = {"error": error_message}
                raise
            finally:
                duration_ms = (time.time() - start_time) * 1000

                # Create and save interaction log
                interaction_log = _create_interaction_log(
                    interaction_type=interaction_type,
                    source=source,
                    tenant_id=tenant_id,
                    input_data=input_data,
                    output_data=output_data,
                    duration_ms=duration_ms,
                    success=success,
                    error_message=error_message,
                    session_id=session_id,
                    user_id=user_id,
                    metadata={"function_name": func.__name__},
                )

                try:
                    service = InteractionService()
                    await service.log_interaction(interaction_log)
                except Exception as log_error:
                    logger.error(f"Failed to log interaction: {log_error}")

            return result

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            error_message = None
            result = None

            # Extract identifiers
            tenant_id = extract_tenant(args, kwargs) if extract_tenant else "default"
            session_id = extract_session(args, kwargs) if extract_session else None
            user_id = extract_user(args, kwargs) if extract_user else None

            # Capture input
            input_data = {
                "function": func.__name__,
                "args": [str(arg) for arg in args],
                "kwargs": {k: str(v) for k, v in kwargs.items()},
            }

            try:
                result = func(*args, **kwargs)
                output_data = {"result": str(result)[:1000]}  # Limit size
            except Exception as e:
                success = False
                error_message = str(e)
                output_data = {"error": error_message}
                raise
            finally:
                duration_ms = (time.time() - start_time) * 1000

                # Create interaction log
                interaction_log = _create_interaction_log(
                    interaction_type=interaction_type,
                    source=source,
                    tenant_id=tenant_id,
                    input_data=input_data,
                    output_data=output_data,
                    duration_ms=duration_ms,
                    success=success,
                    error_message=error_message,
                    session_id=session_id,
                    user_id=user_id,
                    metadata={"function_name": func.__name__},
                )

                # Log synchronously (in production, use a queue)
                logger.info(f"Interaction logged: {interaction_log.interaction_id}")

            return result

        return async_wrapper if is_async else sync_wrapper

    return decorator


def track_chat_interaction(
    extract_tenant: Optional[Callable] = None,
    extract_session: Optional[Callable] = None,
    extract_user: Optional[Callable] = None,
):
    """Decorator specifically for chat interactions."""
    return track_ai_interaction(
        interaction_type=InteractionType.CHAT_MESSAGE,
        source=InteractionSource.USER,
        extract_tenant=extract_tenant,
        extract_session=extract_session,
        extract_user=extract_user,
    )


def track_function_call(
    extract_tenant: Optional[Callable] = None,
    extract_session: Optional[Callable] = None,
):
    """Decorator for tracking function/tool calls."""
    return track_ai_interaction(
        interaction_type=InteractionType.FUNCTION_CALL,
        source=InteractionSource.AI,
        extract_tenant=extract_tenant,
        extract_session=extract_session,
    )


def track_api_interaction(
    extract_tenant: Optional[Callable] = None,
    extract_user: Optional[Callable] = None,
):
    """Decorator for tracking API requests."""
    return track_ai_interaction(
        interaction_type=InteractionType.API_REQUEST,
        source=InteractionSource.USER,
        extract_tenant=extract_tenant,
        extract_user=extract_user,
    )


def track_flow_completion(
    extract_tenant: Optional[Callable] = None,
    extract_session: Optional[Callable] = None,
):
    """Decorator for tracking flow completions."""
    return track_ai_interaction(
        interaction_type=InteractionType.FLOW_COMPLETION,
        source=InteractionSource.SYSTEM,
        extract_tenant=extract_tenant,
        extract_session=extract_session,
    )

