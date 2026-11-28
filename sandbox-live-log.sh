#!/usr/bin/env bash
set -euo pipefail


log stream --style compact --predicate 'sender=="Sandbox"'
# You can add AND to the predicate

#After the fact: look back over a recent time window:
#log show --last 5m --style compact --predicate 'sender=="Sandbox"'
