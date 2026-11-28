#!/usr/bin/env bash

cfgdir=$(mktemp -d)
open -na "Brave Browser" --args --proxy-server="127.0.0.1:8080" --user-data-dir="$cfgdir"

# First usage instructions
# When you visit `google.com`, it will say that the certificate is sus.
# Any other website will also be sus
# `mitm.it` has instructions to trust the mitm certificate.
