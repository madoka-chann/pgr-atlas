#!/bin/bash
cd "$(dirname "$0")"; for n in $(seq 270); do [ -f done/$1 ] && { cat done/$1; grep -iE "error|包围|Traceback" log/$1.log | head; echo "看图：batch/look/$1.jpg"; exit; }; sleep 2; done; echo 还没出完
