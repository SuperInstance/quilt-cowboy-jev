"""quilt-cowboy: The rider of the Quilt substrate.

The cowboy is the human (or agent acting as human) who:
- Wakes up first
- Reads the witness
- Refines the substrate
- Writes the morning report
- Rides again

Includes JEV-Diffusion integration for morning synthesis.
"""
from .cowboy import Cowboy
from .cowboy_reactor import CowboyReactor
from .jev_diffusion import CowboyDiffusion, fnv1a_64

__version__ = "1.1.0"
