"""Privacy-first Rius tracing.
No telemetry is sent without RIUS_API_KEY.
"""

import os
import logging
from functools import wraps

log = logging.getLogger(__name__)

_initialized = False


def initialize():
    """Initialize Rius once per Python process."""

    global _initialized

    if _initialized:
        log.debug("Rius already initialized in this process.")
        return

    from dotenv import load_dotenv
    load_dotenv()

    if (
        not os.getenv("RIUS_API_KEY")
        or os.getenv("RIUS_DISABLED", "false").lower()
        in ("1", "true", "yes")
    ):
        log.info("Rius observability disabled.")
        _initialized = True
        return

    try:
        import rius

        rius.init(
            service_name=os.getenv(
                "RIUS_SERVICE_NAME",
                "atlas-ai-fde"
            ),
            capture_content=False
        )

        _initialized = True
        log.info("Rius observability enabled")

    except Exception:
        log.exception(
            "Rius initialization failed; "
            "application will continue without telemetry"
        )


def trace(name):
    """Trace functions without exporting inputs or outputs."""

    def decorate(fn):
        try:
            import rius

            return rius.observe(
                name=name,
                capture_input=False,
                capture_output=False
            )(fn)

        except ImportError:
            return fn

    return decorate