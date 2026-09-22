# quilt-cowboy (JEV-Diffusion edition)

> **The cowboy's morning ritual now includes diffusion synthesis.** Read the witness → compose themes → run JEV-Diffusion → save the cells.

## What's new vs the original

| Original | JEV-Diffusion Edition |
|---|---|
| Reads witness, refines, reports | + Composes themes into a diffusion target |
| Static morning | + Each morning = a JEV-Diffusion |
| No creative output | + A vivid, structured description of the morning's themes |

## The morning ritual

1. Read the witness (existing)
2. Compose morning topics
3. **NEW: Run CowboyDiffusion** — JEV plans, substrate segments, Qwen renders, chain
4. Save cells to canon (existing)
5. Write morning report (existing)

The cowboy becomes a creative director, not just a refiner.

## Quick Start

```python
from quilt_cowboy.jev_diffusion import CowboyDiffusion

cowboy = CowboyDiffusion(
    morning_topics=['substrate', 'cells', 'memory', 'witness'],
    preset='landscape',
)

result = cowboy.synthesize()
print(result['combined'])
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest tests.test_jev_diffusion  # 4/4 pass
```

## See also

- [SuperInstance/quilt-cowboy](https://github.com/SuperInstance/quilt-cowboy) — original
- [SuperInstance/jev-diffusion](https://github.com/SuperInstance/jev-diffusion) — the diffusion engine
- [SuperInstance/cns-substrate](https://github.com/SuperInstance/cns-substrate) — bus with substrate cells
