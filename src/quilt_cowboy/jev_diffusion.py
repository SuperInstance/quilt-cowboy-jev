"""
JEV-Diffusion integration for quilt-cowboy.

The cowboy's morning ritual now includes "diffusion synthesis":
- Read the witness
- Compose a diffusion target from the morning's themes
- Run JEV-Diffusion to plan + segment + render
- Save the cells to the canon with prev_hash chain

The cowboy becomes a creative director, not just a refiner.
"""
from __future__ import annotations
import json
import os
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# FNV-1a 64-bit
FNV_OFFSET = 0xcbf29ce484222325
FNV_PRIME = 0x100000001b3


def fnv1a_64(text: str) -> str:
    h = FNV_OFFSET
    for byte in text.encode('utf-8'):
        h ^= byte
        h = (h * FNV_PRIME) & 0xffffffffffffffff
    return f"0x{h:016x}"


def call_jev(state: str, questions: dict) -> dict:
    req = json.dumps({'model': 'jev-latest', 'state': state, 'questions': questions}).encode()
    http_req = urllib.request.Request(
        'https://api.typesafe.ai/v1/systemone',
        data=req,
        headers={'Authorization': f'Bearer {os.environ["TYPESAFEAI_KEY"]}', 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(http_req, timeout=60) as r:
        return json.loads(r.read())


def call_qwen(prompt: str, max_tokens: int = 1500) -> str:
    req = json.dumps({
        'model': 'Qwen/Qwen3-235B-A22B-Instruct-2507',
        'messages': [{'role': 'user', 'content': prompt}],
        'max_tokens': max_tokens,
        'temperature': 0.8,
    }).encode()
    http_req = urllib.request.Request(
        'https://api.deepinfra.com/v1/openai/chat/completions',
        data=req,
        headers={'Authorization': f'Bearer {os.environ["DEEPINFRA_TOKEN"]}', 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(http_req, timeout=60) as r:
        return json.loads(r.read())['choices'][0]['message']['content']


@dataclass
class CowboyDiffusion:
    """The cowboy's diffusion synthesis for the morning ritual."""
    morning_topics: list
    preset: str = 'landscape'
    iterations: int = 2
    output_dir: Optional[Path] = None
    
    def synthesize(self) -> dict:
        """Run a JEV-Diffusion based on the morning's topics.
        
        Returns the diffusion result with full cell chain.
        """
        if not self.morning_topics:
            return {'error': 'no topics'}
        
        # Combine topics into a target
        target = ' / '.join(self.morning_topics[:3])
        
        # JEV plans
        plan_resp = call_jev(target, {
            'mood': {
                'type': 'choice',
                'instructions': 'What mood fits these morning topics?',
                'criteria': {'serene': 'calm', 'dramatic': 'intense', 'mysterious': 'moody', 'vibrant': 'bright'},
            },
            'palette': {
                'type': 'choice',
                'instructions': 'What palette?',
                'criteria': {'warm': 'amber/rose', 'cool': 'indigo/silver', 'monochromatic': 'shades of slate'},
            },
        })
        plan = {
            'regions': self.preset,
            'mood': plan_resp['answers']['mood']['choice'],
            'palette': plan_resp['answers']['palette']['choice'],
            'lighting': 1.0,
        }
        
        # Substrate segments (landscape preset by default)
        presets = {
            'landscape': ['sky', 'horizon', 'midground', 'foreground'],
            'portrait': ['background', 'head', 'shoulders', 'hands', 'accent'],
            'abstract': ['composition_1', 'composition_2', 'composition_3', 'composition_4'],
        }
        regions = presets.get(self.preset, presets['landscape'])
        
        # Render cells with Qwen (alternating)
        prev_hash = '0x0000000000000000'
        cells = []
        rendered = []
        for i, region in enumerate(regions):
            prompt = f"""Render the {region} of this morning's diffusion:

MORNING TOPICS: {', '.join(self.morning_topics)}
TARGET: {target}
PLAN: {plan}

Write 3-5 vivid sentences for the {region}. Connect to the cowboy's themes.

{region.upper()}:"""
            content = call_qwen(prompt, max_tokens=500)
            
            cell_hash = fnv1a_64(f'{prev_hash}|{region}|{content}')
            cells.append({
                'cell_id': f'cowboy-{region}',
                'region': region,
                'content': content,
                'hash': cell_hash,
                'prev_hash': prev_hash,
            })
            rendered.append(content)
            prev_hash = cell_hash
        
        # Unify
        unified_prompt = f"""Combine these cell descriptions into a unified image description.

TARGET: {target}
PLAN: {plan}

CELLS:
{chr(10).join(f'**{c["region"].upper()}**: {c["content"]}' for c in cells)}

UNIFIED DESCRIPTION:"""
        unified = call_qwen(unified_prompt, max_tokens=1000)
        
        final_hash = fnv1a_64(f'{prev_hash}|unified|{unified}')
        
        result = {
            'morning_topics': self.morning_topics,
            'target': target,
            'plan': plan,
            'cells': cells,
            'combined': unified,
            'final_hash': final_hash,
            'timestamp': time.time(),
        }
        
        # Save if output_dir
        if self.output_dir:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            output_file = self.output_dir / f'diffusion-{int(time.time())}-{final_hash[:12]}.json'
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2)
        
        return result
