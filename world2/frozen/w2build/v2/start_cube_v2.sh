#!/bin/bash
# Serve the version-2 model on port 4002. Only one Cube server can run at a time (they share Cube Store ports),
# so this stops the version-1 server on 4001. Restore it afterwards with /home/claude/w2build/model/start_cube.sh.
pg_isready -h /tmp -p 5433 -q || /home/claude/w2build/model/start_cube.sh >/dev/null 2>&1
if ! curl -s -m3 localhost:4002/readyz | grep -q HEALTH; then
  pgrep -af "node index.js" | awk '{print $1}' | xargs -r kill 2>/dev/null; pkill -f cubestored 2>/dev/null; sleep 3
  cd /home/claude/w2build/v2/cube && (nohup node index.js > /home/claude/w2build/v2/cube_run.log 2>&1 &)
  for i in $(seq 1 40); do curl -s -m3 localhost:4002/readyz | grep -q HEALTH && break; sleep 2; done
fi
curl -s -m3 localhost:4002/readyz; echo
