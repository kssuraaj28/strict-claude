#!/usr/bin/env -u VIRTUAL_ENV -S uv run
# I think that this unsets VIRTUAL_ENV or something
# If an existing uv script calls, we'd have a warning I guess
"""Writes output meant to be sourced by a shell script"""
# TODO: I'd like to not have .py as the extension
# pyright: standard
import json
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import requests


@dataclass(frozen=True)
class InputData:
    '''relax relaxes so that claude is a better sensible default. 
    You should be able to write to the working directory, and run other commands.
    In the future, we can be more fine-grained'''
    claude_cfg_dir : ResolvedPath
    proxy_port : int
    relax : bool
    extra_sb : str

@dataclass(frozen=True)
class ResolvedPath:
    content: Path
    def __init__(self, path: str | Path):
        object.__setattr__(self, "content", Path(path).resolve())

    def shlex_quote(self):
        import shlex
        return shlex.quote(str(self.content))

# binary path
def resolved_binpath(inp: str):
    ret = shutil.which(inp)
    if ret is None:
        raise TypeError
    return  ResolvedPath(ret)

CLAUDE_PATH = resolved_binpath('claude')
SECURITY_PATH = resolved_binpath('security')
BASH_PATH = ResolvedPath(Path(__file__).parent / 'bash_norc')
EXTRA_SB_PATH = ResolvedPath(Path.cwd() / '.strict-claude-sb-extra')

def generate_seatbelt_and_env(inp_data: InputData):
    # claude_cfg
    if not inp_data.claude_cfg_dir.content.is_dir():
        raise RuntimeError(f"{inp_data.claude_cfg_dir} is not a valid directory")


    proxy_addr = f'http://127.0.0.1:{inp_data.proxy_port}'

    def gen_proxy_certfile():
        proxy_certfile = Path(tempfile.mkdtemp()) / "mitm-cert.pem"

        r = requests.get(
            "http://mitm.it/cert/pem",
            proxies={"http": proxy_addr},
            timeout=10,
        )
        r.raise_for_status()
        proxy_certfile.write_bytes(r.content)  # The public cert
        return ResolvedPath(proxy_certfile)

    proxy_certfile = gen_proxy_certfile()
    cwd = ResolvedPath(Path.cwd())
    claude_tmp = ResolvedPath(f"/private/tmp/claude-{os.getuid()}")

    paths = [
        "/opt/homebrew/bin",
        "/opt/homebrew/sbin",
        "/usr/local/bin",
        "/usr/bin",
        "/bin",
        "/usr/sbin",
        "/sbin",
    ]
    paths = [ResolvedPath(f).shlex_quote() for f in paths]

    relax_sb: str = ''
    if inp_data.relax:
        # The /tmp write is a little bit extra, but okay
        # There's a bashrc error, but whatever. I could probable PATH override
        relax_sb =f'''
(allow process-exec) ; Need to allow everything
(allow file-read* (subpath "/opt/homebrew"))  ; Makes me a little sad
{('\n'.join([f'(allow file-read* (subpath "{f}"))' for f in paths]))}
{inp_data.extra_sb}

(allow file-read* (literal "{BASH_PATH.shlex_quote()}")) 

(allow file-read-metadata (subpath "/"))  ; For some realpath thing

(allow file* (subpath "{ResolvedPath("/tmp").shlex_quote()}")) 
(allow file* (subpath "{cwd.shlex_quote()}"))
(deny file* (literal "{EXTRA_SB_PATH.shlex_quote()}")) 
'''
# TODO: This deny thing is really a negative spec.
# Why is it okay here?
# We could not have this, and it would still probably work, because the effects of 
# the update will only hold in the next session

    sb = f'''
(version 1)
(deny default) ; Deny everything
(import "system.sb") ; Some Macos stuff sb = seatbelt

; literal | regex | subpath
(allow process-exec (literal "{CLAUDE_PATH.shlex_quote()}")) ; Allow to run the current command
; Scratchpad.. Maybe control this too.. Maybe make it a regex of things starting with claude
(allow file* (subpath "{claude_tmp.shlex_quote()}"))
(allow file* (subpath "{inp_data.claude_cfg_dir.shlex_quote()}"))

; I'm curious how claude gets to know the path.
; In any case, claude fails without this
(allow file-read* (literal "{cwd.shlex_quote()}")) 
(allow file-read* (literal "{proxy_certfile.shlex_quote()}"))

(allow network-outbound (remote ip "localhost:{inp_data.proxy_port}"))

(allow file-ioctl  ;Otherwise, the terminal gets cooked
    (regex #"^/dev/ttys[0-9]+$"))

; Trying to get it to log in
(allow mach-lookup (global-name "com.apple.SecurityServer"))
; local is only for file paths. global-name is something else

(allow process-fork)
(allow process-exec (with no-sandbox) (literal "{SECURITY_PATH.shlex_quote()}"))

{relax_sb}
'''
    env = {k: v for k, v in os.environ.items() if k in {'COLORTERM','LOGNAME', 'PWD', 'HOME', 'TERM', 'USER', 'SHELL'}}
    env['PATH'] = ":".join(paths)
    env['HTTPS_PROXY'] = proxy_addr
    env['NODE_EXTRA_CA_CERTS'] = proxy_certfile.shlex_quote()
    env['CLAUDE_CONFIG_DIR'] = inp_data.claude_cfg_dir.shlex_quote()
    env['CLAUDE_CODE_SHELL'] = BASH_PATH.shlex_quote()
    return sb, env


def get_inp_data() -> InputData:
    """Construct InputData. A mix of environment variables and files in the current directory are used"""
    inp_data = json.loads(os.environ["STRICT_CLAUDE_CFG"])
    cfgdir = ResolvedPath(inp_data['claude_cfg_dir'])
    port = inp_data['proxy_port']
    relax = inp_data['relax']
    extra_sb_path = EXTRA_SB_PATH.content
    extra_sb = extra_sb_path.read_text(encoding="utf-8") if extra_sb_path.is_file() else ''
    return InputData(cfgdir,port, relax, extra_sb)


if __name__ == '__main__':
    inp_data = get_inp_data()
    sb, env = generate_seatbelt_and_env(inp_data)
    os.execvpe('sandbox-exec', ['sandbox-exec', '-p', sb, str(CLAUDE_PATH.content) , *sys.argv[1:]], env)   
    # os.execvpe('sandbox-exec', ['sandbox-exec', '-p', sb, 'env'], env)
    # os.execvpe('sandbox-exec', ['sandbox-exec', '-p', sb, '/opt/homebrew/bin/python3', '-c', 'print("hello")'],env)

