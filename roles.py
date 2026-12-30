"""Trace images back to material slots, including fallback sources."""
from collections import defaultdict
from container_glb import element


def usage(doc):
    uses = defaultdict(set)
    textures = doc.get('textures', [])
    for number, material in enumerate(doc.get('materials', [])):
        name = str(material.get('name') or 'material')[:80]
        stack = [material]
        while stack:
            obj = stack.pop()
            for key, info in obj.items():
                if not isinstance(info, dict):
                    continue
                if not key.endswith('Texture') or 'index' not in info:
                    stack.append(info)
                    continue
                texture = element(textures, info['index'])
                for source in [texture, *texture.get('extensions', {}).values()]:
                    if isinstance(source, dict) and 'source' in source:
                        i = source['source']
                        element(doc.get('images', []), i)
                        uses[i].add(f'{number}:{name}/{key}')
    return uses
