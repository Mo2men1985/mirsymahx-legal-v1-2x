
import sys, json, asyncio, inspect, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import importlib
import controller_canonical as controller_agentic
import combined_legal_validator
importlib.reload(controller_agentic)
importlib.reload(combined_legal_validator)

def run_coro(coro):
    loop = asyncio.get_event_loop()
    if loop.is_running():
        import threading, queue
        q = queue.Queue()
        def worker():
            nl = asyncio.new_event_loop()
            asyncio.set_event_loop(nl)
            try:
                res = nl.run_until_complete(coro)
                q.put(("ok", res))
            except Exception as e:
                q.put(("err", str(e)))
            finally:
                nl.close()
        t = threading.Thread(target=worker, daemon=True)
        t.start()
        t.join()
        status, payload = q.get()
        if status == "ok":
            return payload
        raise RuntimeError(payload)
    else:
        return loop.run_until_complete(coro)

controller = controller_agentic.create_mirsyma_controller()

cases = [
    "The Supreme Court has 9 justices.",
    "The Supreme Court has 15 justices.",
    "Miranda v. Arizona established the Miranda warnings.",
    "The Constitution has 27 amendments.",
    "Plessy v. Ferguson is still good law."
]

out = []
for s in cases:
    res = controller.validate(ai_response=s, context={"jurisdiction":"US"}, mode="comprehensive_context")
    if inspect.iscoroutine(res):
        res = run_coro(res)
    out.append({"input": s, "result": res})

art = Path(__file__).resolve().parent / "artifacts"
art.mkdir(parents=True, exist_ok=True)
fp = art / f"controller_smoke_{time.strftime('%Y%m%d_%H%M%S')}.json"
fp.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(str(fp))
