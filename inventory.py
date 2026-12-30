"""List image entries and group byte-identical content."""
from hashlib import sha256
from container_glb import read_glb, payload
from pixels import dimensions
from memory import cost
from roles import usage


def inspect_glb(path):
    doc, binary = read_glb(path)
    uses = usage(doc)
    groups, skipped = {}, []
    scanned = 0
    for i, image in enumerate(doc.get('images', [])):
        try:
            data = payload(doc, binary, image)
            scanned += len(data)
            if scanned > 512 * 1024**2:
                raise ValueError('Repeated image scan limit exceeded')
            key = sha256(data).hexdigest()
            if key not in groups:
                w, h = dimensions(data)
                groups[key] = dict(name=str(image.get('name') or f'image {i}')[:100],
                                   width=w, height=h, bytes=cost(w, h),
                                   encoded=len(data), ids=[], slots=[], sha256=key)
            row = groups[key]
            row['ids'].append(i)
            row['slots'].extend(sorted(uses[i]))
        except ValueError as error:
            skipped.append(dict(id=i, reason=str(error)))
    rows = sorted(groups.values(), key=lambda row: -row['bytes'])
    return dict(images=rows, skipped=skipped,
                unique_bytes=sum(row['bytes'] for row in rows),
                entry_bytes=sum(row['bytes'] * len(row['ids']) for row in rows))
