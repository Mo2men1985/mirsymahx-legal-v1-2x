
from typing import List, Dict

class IsotonicCalibrator:
    def __init__(self, xs: List[float]=None, ys: List[float]=None):
        self.breakpoints: List[float] = []
        self.values: List[float] = []
        if xs is not None and ys is not None and len(xs)>0:
            self.fit(xs, ys)

    def fit(self, xs: List[float], ys: List[float]):
        data = sorted(zip(xs, ys), key=lambda t: t[0])
        blocks = [{'sumw':1.0, 'sumy':float(y), 'x_min':x, 'x_max':x} for x,y in data]
        i = 0
        while i < len(blocks)-1:
            vi = blocks[i]['sumy']/blocks[i]['sumw']
            vj = blocks[i+1]['sumy']/blocks[i+1]['sumw']
            if vi > vj:
                blocks[i]['sumw'] += blocks[i+1]['sumw']
                blocks[i]['sumy'] += blocks[i+1]['sumy']
                blocks[i]['x_max'] = blocks[i+1]['x_max']
                del blocks[i+1]
                if i>0: i-=1
            else:
                i+=1
        self.breakpoints = [0.0]
        self.values = []
        for b in blocks:
            self.values.append(b['sumy']/b['sumw'])
            self.breakpoints.append(b['x_max'])
        self.breakpoints[-1] = 1.0

    def predict(self, x: float) -> float:
        if not self.breakpoints:
            return x
        x = max(0.0, min(1.0, float(x)))
        for i in range(len(self.breakpoints)-1):
            lo, hi = self.breakpoints[i], self.breakpoints[i+1]
            if lo <= x <= hi:
                return max(0.0, min(1.0, self.values[i]))
        return max(0.0, min(1.0, self.values[-1]))

    def to_dict(self) -> Dict:
        return {'breakpoints': self.breakpoints, 'values': self.values}

    @classmethod
    def from_dict(cls, d: Dict):
        obj = cls()
        obj.breakpoints = d.get('breakpoints', [])
        obj.values = d.get('values', [])
        return obj

    def save(self, path: str):
        import json, os
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            import json; json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: str):
        import json
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))
