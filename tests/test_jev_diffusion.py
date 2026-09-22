"""Tests for the cowboy's JEV-Diffusion integration."""
import unittest
import sys
import os
import types

# Stub quilt_bus to avoid import error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
quilt_bus = types.ModuleType('quilt_bus')
quilt_bus.Event = type('Event', (), {})
quilt_bus.EventBus = type('EventBus', (), {})
sys.modules['quilt_bus'] = quilt_bus

from quilt_cowboy.jev_diffusion import fnv1a_64, CowboyDiffusion


class TestFNV1a(unittest.TestCase):
    def test_fleet_canary(self):
        self.assertEqual(fnv1a_64('café Δ 日本語'), '0x24a555471370b18d')
    
    def test_hash_determinism(self):
        self.assertEqual(fnv1a_64('hello'), fnv1a_64('hello'))


class TestCowboyDiffusion(unittest.TestCase):
    def test_creation(self):
        d = CowboyDiffusion(morning_topics=['substrate', 'cells', 'memory'])
        self.assertEqual(d.preset, 'landscape')
        self.assertEqual(d.iterations, 2)
    
    def test_no_topics_returns_error(self):
        d = CowboyDiffusion(morning_topics=[])
        result = d.synthesize()
        self.assertIn('error', result)


if __name__ == '__main__':
    unittest.main(verbosity=2)
