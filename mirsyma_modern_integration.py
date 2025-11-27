# mirsyma_modern_integration.py
# Fully patched, controller-compatible module.
# - Provides integrate_with_existing_mirsyma_config(controller, project_root=None, tier="enhanced")
# - Uses module-relative modern_tools discovery (not CWD)
# - Optionally attaches controller.file_validate(...) for file/directory text validation
# - Safely loads config (JSON first, YAML if available) and applies env var overrides
# - Never raises on integration failure; returns False and logs at INFO

from __future__ import annotations

import sys, os, json, logging, inspect, asyncio
from typing import Optional, Iterable, Dict, Any, List
from pathlib import Path
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# ---------- Prefer module-relative "modern_tools" over CWD ----------
try:
    _ROOT = Path(__file__).resolve().parent
    _MT = _ROOT / "modern_tools"
    if _MT.exists() and str(_MT) not in sys.path:
        sys.path.insert(0, str(_MT))
        print(f"✅ Added modern tools path (module-relative): {_MT}")
except Exception:
    pass


def _deep_merge(base, extra):
    if not isinstance(base, dict) or not isinstance(extra, dict):
        return extra
    out = dict(base)
    for k, v in extra.items():
        out[k] = _deep_merge(base.get(k), v)
    return out


def _load_cfg(project_root: Optional[Path]) -> Dict[str, Any]:
    """
    Load configuration with precedence:
      JSON (project_root or module dir) -> YAML (if PyYAML available) -> ENV overrides
    """
    cfg: Dict[str, Any] = {}

    # 1) JSON
    json_candidates: List[Path] = []
    if project_root:
        json_candidates.append(Path(project_root) / "mirsyma_config.json")
    json_candidates.append(_ROOT / "mirsyma_config.json")
    json_candidates.append(Path.cwd() / "mirsyma_config.json")

    for p in json_candidates:
        try:
            if p.exists():
                cfg = _deep_merge(cfg, json.loads(p.read_text(encoding="utf-8")))
                break
        except Exception as e:
            logger.info("Skipping JSON config %s: %s", p, e)

    # 2) YAML (optional)
    try:
        import yaml  # type: ignore
        yaml_candidates: List[Path] = []
        if project_root:
            yaml_candidates.append(Path(project_root) / "mirsyma_config.yaml")
        yaml_candidates.append(_ROOT / "mirsyma_config.yaml")
        yaml_candidates.append(Path.cwd() / "mirsyma_config.yaml")
        for p in yaml_candidates:
            try:
                if p.exists():
                    y = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
                    cfg = _deep_merge(cfg, y)
                    break
            except Exception as e:
                logger.info("Skipping YAML config %s: %s", p, e)
    except Exception:
        # pyyaml not installed; fine
        pass

    # 3) ENV overrides
    db = cfg.setdefault("database", {})
    sem = cfg.setdefault("semantic", {})
    integ = cfg.setdefault("integrations", {})

    db["courtlistener_api_key"] = os.getenv("COURTLISTENER_API_KEY", db.get("courtlistener_api_key"))
    sem["voyage_api_key"]       = os.getenv("VOYAGE_API_KEY", sem.get("voyage_api_key"))
    sem["openai_api_key"]       = os.getenv("OPENAI_API_KEY", sem.get("openai_api_key"))

    # Normalize integration switches
    ci = integ.setdefault("courtlistener", {})
    vi = integ.setdefault("voyage", {})
    if db.get("courtlistener_api_key"):
        ci.setdefault("enabled", True)
    if sem.get("voyage_api_key"):
        vi.setdefault("enabled", True)

    return cfg


def _run_sync(maybe_awaitable):
    if inspect.isawaitable(maybe_awaitable):
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import threading, queue
                q: "queue.Queue[Any]" = queue.Queue(maxsize=1)
                def _worker():
                    nl = asyncio.new_event_loop()
                    asyncio.set_event_loop(nl)
                    try:
                        q.put(nl.run_until_complete(maybe_awaitable))
                    finally:
                        nl.close()
                t = threading.Thread(target=_worker, daemon=True); t.start(); t.join()
                return q.get()
            return loop.run_until_complete(maybe_awaitable)
        except RuntimeError:
            nl = asyncio.new_event_loop()
            try:
                return nl.run_until_complete(maybe_awaitable)
            finally:
                nl.close()
    return maybe_awaitable


# -------- Optional helper class (kept for compatibility with previous builds) --------
class FixedConfigBasedModernToolsIntegrator:
    """Optional integrator wrapper. Keeps compatibility with earlier code paths."""
    def __init__(self, existing_mirsyma_instance: Any, config_path: Optional[str] = None, tier: str = "enhanced"):
        self.controller = existing_mirsyma_instance
        self.config_path = config_path
        self.tier = tier
        self.integration_layer = None  # lazily populated if modern_tools provides one

        # Attempt to import an optional integration layer (safe if absent)
        try:
            try:
                from modern_tools.integration_layer import MirsymaIntegrationLayer  # type: ignore
            except Exception:
                from integration_layer import MirsymaIntegrationLayer  # type: ignore
            self.integration_layer = MirsymaIntegrationLayer(config_path=config_path, tier=tier)
        except Exception:
            self.integration_layer = None


# -------- Controller-compatible entrypoint expected by controller_agentic --------
def integrate_with_existing_mirsyma_config(controller, project_root: Optional[Path] = None, tier: str = "enhanced") -> bool:
    """
    Attach modern_tools helpers to the controller if available.
    Returns True if integrated; False if skipped. Never raises.
    """
    try:
        cfg = _load_cfg(project_root)
        prefer_local = bool(cfg.get("semantic", {}).get("prefer_local", True))

        # Try to import modern_tools and optional modules
        import importlib
        modern_tools = importlib.import_module("modern_tools")  # noqa: F401
        file_processor = None
        try:
            file_processor = importlib.import_module("modern_tools.file_processor")
        except Exception:
            file_processor = None

        # Optional integration layer (kept for future wiring)
        integrator = FixedConfigBasedModernToolsIntegrator(
            existing_mirsyma_instance=controller,
            config_path=str((project_root or _ROOT) / "mirsyma_config.json"),
            tier=tier
        )

        # Feature flags
        controller.features = getattr(controller, "features", {})
        controller.features["modern_tools"] = True

        # ------------ Attach file-based validation helper ------------
        if not hasattr(controller, "file_validate"):
            def file_validate(path: str | Path | Iterable[str | Path], *, context=None, mode="comprehensive_context"):
                # Accept a single path or an iterable of paths
                def _iter_paths(p):
                    if isinstance(p, (str, Path)):
                        yield Path(p)
                    else:
                        for item in p:
                            yield Path(item)

                results = []
                count = 0
                for p in _iter_paths(path):
                    if p.is_file():
                        # If modern_tools.file_processor provides read_any, use it; else read raw
                        texts: List[str] = []
                        if file_processor and hasattr(file_processor, "read_any"):
                            try:
                                texts = file_processor.read_any(str(p)) or []
                            except Exception:
                                texts = [p.read_text(encoding="utf-8", errors="ignore")]
                        else:
                            texts = [p.read_text(encoding="utf-8", errors="ignore")]
                        for txt in texts:
                            out = controller.validate(ai_response=txt, context=context or {"jurisdiction":"US"}, mode=mode)
                            out = _run_sync(out)
                            results.append({"file": str(p), "input": (txt or "")[:240], "result": out})
                            count += 1
                    elif p.is_dir():
                        for fp in p.rglob("*.txt"):
                            txt = fp.read_text(encoding="utf-8", errors="ignore")
                            out = controller.validate(ai_response=txt, context=context or {"jurisdiction":"US"}, mode=mode)
                            out = _run_sync(out)
                            results.append({"file": str(fp), "input": (txt or "")[:240], "result": out})
                            count += 1
                    else:
                        raise FileNotFoundError(f"No such file or directory: {p}")
                return {"count": count, "results": results}

            controller.file_validate = file_validate
            controller.features["file_validation"] = True

        if hasattr(controller, "logger"):
            controller.logger.info("[OK] Modern tools integration enabled")
        else:
            print("[OK] Modern tools integration enabled")
        return True

    except Exception as e:
        try:
            controller.features = getattr(controller, "features", {})
            controller.features["modern_tools"] = False
        except Exception:
            pass
        if hasattr(controller, "logger"):
            controller.logger.info("[SKIP] Modern tools integration not applied: %s", e)
        else:
            print(f"[SKIP] Modern tools integration not applied: {e}")
        return False


__all__ = [
    "integrate_with_existing_mirsyma_config",
    "FixedConfigBasedModernToolsIntegrator",
]
