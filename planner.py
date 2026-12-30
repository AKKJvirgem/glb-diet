"""Minimize the number of half-resolution steps under a size floor."""
from heapq import heappush, heappop
from memory import cost, smaller


def plan(report, budget, floor=256, protect=()):
    rows = report['images']
    total = report['unique_bytes']
    sizes = [(r['width'], r['height']) for r in rows]
    queue = []

    def offer(i):
        w, h = sizes[i]
        target = smaller(w, h)
        if target != (w, h) and max(target) >= floor:
            # Savings are non-increasing per image: one step drops its top mip.
            heappush(queue, (-4 * w * h, i, target))

    for i, row in enumerate(rows):
        if not set(protect).intersection(row['ids']):
            offer(i)
    steps = 0
    while total > budget and queue:
        delta, i, sizes_next = heappop(queue)
        sizes[i] = sizes_next
        total += delta
        steps += 1
        offer(i)
    edits = []
    for row, (w, h) in zip(rows, sizes):
        if (w, h) != (row['width'], row['height']):
            edits.append(dict(ids=row['ids'], width=w, height=h,
                              saved=row['bytes'] - cost(w, h)))
    return dict(target_bytes=budget, projected_bytes=total, steps=steps,
                reachable=total <= budget, edits=edits)
