#!/usr/bin/env bash
set -euo pipefail


log stream --style compact \
    --predicate 'sender=="Sandbox"
        AND !(eventMessage CONTAINS "ipc-posix-shm")
        AND !(eventMessage CONTAINS "mDNSResponder")
        AND !(eventMessage CONTAINS "system-socket")
        AND !(eventMessage CONTAINS "network-bind")
        AND !(eventMessage CONTAINS "network-outbound")
        AND !(eventMessage CONTAINS "forbidden-exec-sugid")
        AND !(eventMessage CONTAINS "com.apple.")
        AND !(eventMessage CONTAINS "user-preference-read")
        AND !(eventMessage ENDSWITH "/Users")
        AND !(eventMessage ENDSWITH "/dev")

        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /usr/bin.*") 
        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /private.*") 
        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /Library.*") 
        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /opt.*") 
        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /dev/tty") 
        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /bin.*") 
        AND !(eventMessage MATCHES ".*file-read-[a-z-]+ /Users.*") 
        AND !(eventMessage MATCHES ".*file-write-[a-z-]+ .*Caches/claude-cli-nodejs.*") 

        AND !(eventMessage CONTAINS "process-exec* /usr/bin/git") 
        AND !(eventMessage CONTAINS "process-exec* /bin/ps") 
        AND !(eventMessage CONTAINS "process-exec* /bin/sh") 
        AND !(eventMessage CONTAINS "process-exec* /bin/bash") 
        AND !(eventMessage CONTAINS "process-exec* /usr/bin/caffeinate") 

        '
        #AND !(eventMessage CONTAINS "texbin")
        # AND !(eventMessage CONTAINS "/Users")
        # AND !(eventMessage CONTAINS "/Library")
        # AND !(eventMessage CONTAINS "com.apple")
        # AND !(eventMessage CONTAINS "/Users")
        # AND !(eventMessage CONTAINS "user-preference-read")
        #AND !(eventMessage CONTAINS "personal")
# You can add AND to the predicate

#After the fact: look back over a recent time window:
#log show --last 5m --style compact --predicate 'sender=="Sandbox"'

file-write-create 
/Users/sunny/Library/Caches/claude-cli-nodejs/-Users-sunny-Misc-proxy-exps/mcp-logs-plugin-claude-platfo
rm-docs/2026-11-28T23-46-52-349Z.jsonl
