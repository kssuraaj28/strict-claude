#!/usr/bin/env -S uv run --script
"""Writes output meant to be sourced by a shell script"""
# pyright: standard
import json
import shlex
import sys
from pathlib import Path

inp = sys.argv[1]
inp_data = json.loads(inp)
output_data = {}

def set_claude_cfg():
    ret = Path(inp_data["claude_cfg_dir"])
    if not ret.is_dir():
        raise RuntimeError(f"{ret} is not a valid directory")
    output_data['claude_cfg_dir'] = ret

def set_proxy_port():
    prt = inp_data['proxy_port']
    if not isinstance(prt, int):
        raise TypeError
    output_data['proxy_addr'] = f'http://127.0.0.1:{prt}'


def print_final() -> None:
    for k, v in output_data.items():
        print (f"{k}={shlex.quote(str(v))}")

set_claude_cfg()
set_proxy_port()
print_final()
