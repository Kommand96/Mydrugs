#!/bin/bash
for x in "$@"; do echo "$x"; done | xargs -P4 -I{} sh -c "timeout 170 python3 ${P:-pmc4.py} {}"
