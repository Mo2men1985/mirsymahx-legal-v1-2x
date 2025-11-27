
import asyncio
import threading
from typing import Dict, Any

try:
    import MirsymaHXAI_Final_jupyter as mj
    from validation_layers import LegalContext
except Exception:
    mj = None
    LegalContext = None

class _LoopThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.loop = None
        self._ready = threading.Event()

    def run(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self._ready.set()
        self.loop.run_forever()

    def submit(self, coro):
        self._ready.wait()
        return asyncio.run_coroutine_threadsafe(coro, self.loop)

class FinalJupyterAdapter:
    """Safe, re-entrant bridge to the legacy MirsymaHXAI_Final_jupyter async engine.
    Exposes a sync evaluate_statement(text) -> controller-compatible dict.
    """
    def __init__(self):
        if mj is None:
            raise RuntimeError("MirsymaHXAI_Final_jupyter import failed.")
        self.engine = mj.MirsymaHXAI()
        self.loop_thread = _LoopThread()
        self.loop_thread.start()

    async def _eval_async(self, text: str) -> Dict[str, Any]:
        try:
            ctx = LegalContext() if LegalContext else None
        except Exception:
            ctx = None
        try:
            res = await self.engine.run_all_hallucination_checks(text, ctx)
            return {"ok": True, "raw": res}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def evaluate_statement(self, text: str) -> Dict[str, Any]:
        """Heuristic mapping:
          - if any category in run_all_hallucination_checks returns a non-empty list -> INVALID
          - else ABSTAIN (we do not assert valid here)
        Output is shaped to match controller expectations.
        """
        fut = self.loop_thread.submit(self._eval_async(text))
        result = fut.result(timeout=30)
        if not result.get("ok"):
            return {
                "verdict": "abstain",
                "confidence": 0.0,
                "reasons": ["final_jup:error"],
                "evidence": {"spans": []},
                "meta": {"error": result.get("error")}
            }
        raw = result.get("raw") or {}
        # Determine if any hallucination bucket populated
        invalid = False
        first_key = None
        for k, v in raw.items():
            if k == "error": 
                continue
            if isinstance(v, list) and len(v) > 0:
                invalid = True
                first_key = first_key or k
        if invalid:
            return {
                "verdict": "invalid",
                "confidence": 0.95,
                "reasons": [f"final_jup:hallucination:{(first_key if first_key else 'generic')}"],
                "evidence": {"spans": [{"source_id": "final_jup", "text": text}]}
            }
        else:
            return {
                "verdict": "abstain",
                "confidence": 0.0,
                "reasons": ["final_jup:none_detected"],
                "evidence": {"spans": []}
            }
