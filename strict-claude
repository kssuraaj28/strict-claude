#!/usr/bin/env bash
# strict-run.sh CMD [ARGS...] — run CMD under the strictest usable Seatbelt profile.
set -euo pipefail
script_dir="$( cd "$( dirname "$(realpath "${BASH_SOURCE[0]}")" )" >/dev/null 2>&1 && pwd )"

mitm_pm="$(mktemp)-cert"
curl -x http://127.0.0.1:8080 http://mitm.it/cert/pem -o "$mitm_pm" # The public cert
mitm_pm="$(realpath "$mitm_pm")"
# Claude does not use the macos keychain. It's some node nonsense



bin=$(which claude)
bin=$(realpath "$bin") # The realpath is what is checked 

claude_tmp="/private/tmp/claude-$(id -u)"
cfg_dir=$(realpath $CLAUDE_CONFIG_DIR)

# deny default = deny everything
# allow to actually run the binary itself
profile=$(cat <<EOF
(version 1)
(deny default) ; Deny everything
(import "system.sb") ; Some Macos stuff sb = seatbelt

; literal | regex | subpath
(allow process-exec (literal "$bin")) ; Allow to run the current command

(allow file* (subpath "$claude_tmp")) ; Scratchpad.. Maybe control this too..
(allow file* (subpath "$cfg_dir"))


(allow network-outbound (remote ip "localhost:8080"))

(allow file-ioctl  ; Any of these patterns
    (regex #"^/dev/ttys[0-9]+$"))

; Trying to get it to log in
(allow mach-lookup (global-name "com.apple.SecurityServer"))
; local is only for file paths. global-name is something else

(allow process-fork)
(allow process-exec (with no-sandbox) (literal "$(which security)"))



(allow file-read-metadata (literal "$script_dir")) 
(allow file-read-data (literal "$script_dir")) 

(allow file-read-data (literal "$mitm_pm"))
(allow file-read-metadata (literal "$mitm_pm"))


EOF
)

export HTTPS_PROXY="http://localhost:8080" #mitmproxy.sh

export NODE_EXTRA_CA_CERTS="$mitm_pm" #A file with all the certs
exec sandbox-exec -p "$profile" "$bin" "${@:2}"
