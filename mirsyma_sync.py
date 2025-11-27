
import asyncio, threading
from typing import Any, Dict, Optional

from MirsymaHXAI_Final_jupyter import MirsymaHXAI  # type: ignore

def _run_sync(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            result = {}
            def runner():
                result['value'] = asyncio.run(coro)
            t = threading.Thread(target=runner, daemon=True)
            t.start(); t.join()
            return result.get('value')
        else:
            return loop.run_until_complete(coro)
    except Exception:
        return asyncio.run(coro)

class MirsymaSync:
    """Strictly synchronous facade over MirsymaHXAI."""
    def __init__(self, inner: Optional[MirsymaHXAI]=None, **kwargs):
        self.inner = inner or MirsymaHXAI(**kwargs)
    def validate(self, ai_response: str, context: Optional[Dict[str, Any]]=None, **kwargs):
        res = self.inner.validate(ai_response, context=context, **kwargs)
        return _run_sync(res) if hasattr(res, "__await__") else res
    def validate_fast(self, ai_response: str, context: Optional[Dict[str, Any]]=None, **kwargs):
        f = getattr(self.inner, 'validate_fast', None)
        if f is None:
            return self.validate(ai_response, context=context, **kwargs)
        res = f(ai_response, context=context, **kwargs)
        return _run_sync(res) if hasattr(res, "__await__") else res
