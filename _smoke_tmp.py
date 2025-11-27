
import json
from controller_online import MirsymaController
ctl = MirsymaController(mode="offline")
print(json.dumps(ctl.validate("Hearsay is an out-of-court statement offered to prove the truth of the matter asserted.", jurisdiction="federal"), indent=2))
