# GLB Diet

**Which texture should I shrink first?** Give a GLB a memory budget, lock images you care about, and get a short list of resolution changes. Works offline with Python 3.10+ and the standard library.

[Guia em português](GUIA.md) · [Download ZIP](https://github.com/AKKJvirgem/glb-diet/archive/refs/heads/main.zip)

## Try it without a model

Extract the ZIP and open a terminal in the project folder. On Windows, try `py` in place of `python`.

```sh
python demo.py
python diet.py sample.glb --budget 12 --protect 1
```

The demo writes a new material-only GLB with three embedded PNG entries. It refuses to overwrite an existing sample. The scanner only reads your files.

| Demo scenario | Estimated texture cost |
| --- | ---: |
| Count every image entry | 48.00 MiB |
| Share identical cloth images 0 and 2 | 26.67 MiB |
| Also resize cloth from 2048² to 1024², keeping normal map 1 intact | 10.67 MiB |

## Audit your own export

```sh
python diet.py model.glb
python diet.py model.glb --budget 32 --floor 512 --protect 0 --json
python compare.py before.glb after.glb
python -m unittest -v
```

- IDs are image indices in this export. Repeat `--protect` to lock multiple IDs. Locking a duplicate protects its whole group.
- Check material slots, color spaces and samplers before sharing images. Apply edits manually in your source project and re-export. IDs can change.
- The planner minimizes **half-resolution steps**, not perceived quality loss. Each step drops the largest mip level. Since savings decrease along each chain, taking the biggest available saving first minimizes the number of steps. The default minimum new long edge is 256 pixels.
- Exit codes are 0 for success, 1 for a current unique estimate above budget or a comparison increase, and 2 for incomplete scans or errors. A feasible plan does not make an over-budget input pass.

## Model and limits

RGBA8, four bytes per pixel with a full mip chain to 1×1. These estimates exclude geometry, GPU compression, alignment and runtime caching. They are not measurements of VRAM. Byte-identical images are grouped by SHA-256. Re-encoded copies can differ. The comparison reports added and removed content, not semantic matches.

Embedded PNG, JPEG and WebP headers only. External paths and data URIs are never opened. Unsupported images make the report partial. Includes unreferenced and fallback entries. File cap 256 MiB, JSON cap 16 MiB, cumulative image scan cap 512 MiB. This is not a general glTF validator. Use trusted assets.
