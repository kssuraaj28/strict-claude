#!/usr/bin/env bash
set -euo pipefail


log stream --style compact \
    --predicate 'sender=="Sandbox" 
        AND !(eventMessage CONTAINS "private/etc/hosts")
        AND !(eventMessage CONTAINS "private/etc/auto_master")
        AND !(eventMessage CONTAINS "com.apple")
        AND !(eventMessage CONTAINS "texbin")
        AND !(eventMessage CONTAINS "mDNSResponder")
        AND !(eventMessage CONTAINS "/opt/homebrew/bin")
        AND !(eventMessage CONTAINS "/Library")
        AND !(eventMessage CONTAINS "/private/tmp")
        AND !(eventMessage CONTAINS "process-fork")
        AND !(eventMessage CONTAINS "user-preference-read")
        '
        # AND !(eventMessage CONTAINS "/Users")
        #AND !(eventMessage CONTAINS "personal")
# You can add AND to the predicate

#After the fact: look back over a recent time window:
#log show --last 5m --style compact --predicate 'sender=="Sandbox"'

