# Controlling AI
MacOS sandbox for claude

# Normal usage
- In the background, run `mitmproxy.sh`
- `default-cfg-wrapper` runs claude in a strict sandbox, using your `$CLAUDE_CONFIG_DIR`. 
It uses `strict-claude` under the hood.
- Use `sandbox-live-log.sh` to see interesting syscall blocks
- Use `browser-to-proxy.sh` to test the proxy.

# Setup
- The sandbox is too restricted, and `/login` fails. Use unrestricted claude for just the `/login`

# TODOs
- Control which websites are accessed via `mitmproxy.sh`
- Control the current directory that claude gets to know about?
- Automate the mitmproxy + .. other steps into one command..
- Websearch still works.

# Notes
- The error for a missing file is different from the error for a nonexistant file
