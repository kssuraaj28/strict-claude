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

def set_pwd():
    output_data['working_dir'] = Path.cwd()

def set_proxy_port():
    output_data['proxy_port'] = 8080


def print_final() -> None:
    for k, v in output_data.items():
        print (f"{k}={shlex.quote(str(v))}")

set_claude_cfg()
set_pwd()
set_proxy_port()
print_final()
