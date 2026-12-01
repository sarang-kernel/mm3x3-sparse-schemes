#!/bin/bash
# stub instrument: behaviour chosen by the file MODE in the question folder
name=$1; mode=$(cat "$name/MODE" 2>/dev/null); n=$(( $(cat "$name/PASSES" 2>/dev/null || echo 0) + 1 )); echo $n > "$name/PASSES"
case "$mode" in
  wait_stop) for i in $(seq 1 120); do [ -e "$name/STOP" ] && break; sleep 1; done
             if [ -e "$name/STOP" ]; then echo "pass $n saw STOP after ${i}s: $(cat "$name/STOP")" >> "$name/seen"; rm -f "$name/../YIELD" ; echo 32 > "$name/../WORKERS"; echo off > "$name/MODE"; fi ;;
  cap)       echo "CPU cap reached (stub)" > "$name/STOP" ;;
  other)     echo "hand stop (stub)" > "$name/STOP" ;;
  *)         sleep 1 ;;
esac
exit 0
