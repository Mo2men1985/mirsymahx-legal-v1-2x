# Auto-generated registry by Step 5 audit (robust)
from typing import List, Tuple, Callable
import detectors.rule_temporal as m0
import detectors.rule_jurisdiction as m1
import detectors.rule_constitutional as m2

def get_active_detectors() -> List[Tuple[str, Callable]]:
    dets: List[Tuple[str, Callable]] = []
    dets.append(("rule_temporal", m0.check))
    dets.append(("rule_jurisdiction", m1.check))
    dets.append(("rule_constitutional", m2.check))
    return dets
