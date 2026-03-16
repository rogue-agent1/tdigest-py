#!/usr/bin/env python3
"""t-digest for streaming quantile estimation."""
import bisect, math, sys, random

class TDigest:
    def __init__(self, delta=100):
        self.delta = delta; self.centroids = []; self.n = 0
    def add(self, x, w=1):
        bisect.insort(self.centroids, (x, w)); self.n += w
        if len(self.centroids) > self.delta * 3: self._compress()
    def _compress(self):
        if not self.centroids: return
        random.shuffle(self.centroids)
        self.centroids.sort()
        merged = [self.centroids[0]]
        for mean, weight in self.centroids[1:]:
            cm, cw = merged[-1]
            if cw + weight <= self.delta:
                merged[-1] = ((cm * cw + mean * weight) / (cw + weight), cw + weight)
            else:
                merged.append((mean, weight))
        self.centroids = merged
    def quantile(self, q):
        if not self.centroids: return 0
        target = q * self.n; cumulative = 0
        for mean, weight in self.centroids:
            cumulative += weight
            if cumulative >= target: return mean
        return self.centroids[-1][0]

if __name__ == "__main__":
    td = TDigest()
    data = [random.gauss(100, 15) for _ in range(10000)]
    for x in data: td.add(x)
    for q in [0.25, 0.5, 0.75, 0.90, 0.99]:
        actual = sorted(data)[int(q * len(data))]
        print(f"p{int(q*100):02d}: est={td.quantile(q):.1f}  actual={actual:.1f}")
