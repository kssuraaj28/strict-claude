#!/usr/bin/env -S uv run
"""Writes output meant to be sourced by a shell script"""
# pyright: standard
import json
import shlex
import sys
import tempfile
from pathlib import Path

import requests

inp = sys.argv[1]
inp_data = json.loads(inp)
output_data = {}

def set_claude_cfg():
    ret = Path(inp_data["claude_cfg_dir"]).resolve()
    if not ret.is_dir():
        raise RuntimeError(f"{ret} is not a valid directory")
    output_data['claude_cfg_dir'] = ret

def set_proxy():
    prt = inp_data['proxy_port']
    if not isinstance(prt, int):
        raise TypeError
    addr = f'http://127.0.0.1:{prt}'
    certfile = Path(tempfile.mkdtemp()).resolve() / "mitm-cert.pem"

    r = requests.get(
        "http://mitm.it/cert/pem",
        proxies={"http": addr},
        timeout=10,
    )
    r.raise_for_status()
    certfile.write_bytes(r.content)  # The public cert

    output_data['proxy_addr'] = addr
    output_data['mitm_pm'] = certfile

def set_cwd():
    output_data['cwd'] = Path.cwd().resolve()


def print_final() -> None:
    for k, v in output_data.items():
        print (f"{k}={shlex.quote(str(v))}")

set_claude_cfg()
set_proxy()
set_cwd()
print_final()
