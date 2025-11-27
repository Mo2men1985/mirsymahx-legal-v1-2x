"""
Unified canonical controller entrypoint for MirsymaHX.

This module exposes a single factory, `create_mirsyma_controller()`, which
returns an instance of the appropriate controller based on the configured
runtime mode. It unifies multiple legacy controllers into a single
entrypoint, ensuring that the core "No span → ABSTAIN" principle is enforced
consistently. Supported modes are:

  - offline: use the fast, purely local controller with lightweight pattern
    checks. This mode performs no network requests and is suitable for CI
    or air‑gapped environments.

  - online / semantic / hybrid / private-embeds: use the online controller,
    which delegates to premium validation (e.g. CourtListener, Eyecite and
    Voyage AI) via the premium router. This mode may incur API costs but
    produces higher recall and attaches evidence spans.

Regardless of mode, if the final verdict is valid but no evidence spans are
present, or the confidence is below the configured `MIRSYMA_TAU`, the
controller will abstain.
"""

import os


def create_mirsyma_controller() -> object:
    """Return a controller instance appropriate for the current runtime mode.

    The `MIRSYMA_MODE` environment variable controls which controller is
    returned. Values are case‑insensitive and defaults to "offline".

    Returns
    -------
    object
        An object implementing a `validate(ai_response: str, context: dict)`
        method that returns a structured decision containing a verdict,
        confidence, reasons and evidence spans.
    """
    mode = os.getenv("MIRSYMA_MODE", "offline").strip().lower()
    # Import controllers lazily to avoid circular imports. Note that
    # controller_online.py imports this module to get the factory function
    # during its own initialization. Importing within the function prevents
    # the import cycle from executing at module import time.
    if mode in {"online", "semantic", "hybrid", "private-embeds"}:
        # Import the online controller class lazily to avoid circular imports. The
        # online controller delegates to premium validation and attaches spans.
        from controller_online import MirsymaController  # type: ignore
        return MirsymaController()
    else:
        # Use the offline/hybrid controller for all other modes. It uses only
        # local pattern checks and has no network dependencies.
        from controller_hybrid import create_mirsyma_controller as _create_offline  # type: ignore
        return _create_offline()
