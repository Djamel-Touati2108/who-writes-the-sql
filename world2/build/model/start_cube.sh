#!/bin/bash
# Start Postgres (port 5433) and the World 2 Cube server on port 4001. Stops the Experiment 1 Cube if running (they share Cube Store ports).
pg_isready -h /tmp -p 5433 -q || { mkdir -p /tmp/pglog; chown pgrun /tmp/pglog; su pgrun -c "/usr/lib/postgresql/16/bin/pg_ctl -D /home/claude/exp1/pgdata -l /tmp/pglog/pg.log -o '-p 5433 -k /tmp' start" >/dev/null 2>&1; for i in 1 2 3 4 5; do pg_isready -h /tmp -p 5433 -q && break; sleep 2; done; }
if ! curl -s -m3 localhost:4001/readyz | grep -q HEALTH; then
  pkill -f "/home/claude/exp1/cube" 2>/dev/null; pgrep -af "node index.js" | grep -v w2build | awk '{print $1}' | xargs -r kill 2>/dev/null; pkill -f cubestored 2>/dev/null; sleep 2
  cd /home/claude/w2build/model/cube && (nohup node index.js > /home/claude/w2build/model/cube_run.log 2>&1 &)
  for i in $(seq 1 40); do curl -s -m3 localhost:4001/readyz | grep -q HEALTH && break; sleep 2; done
fi
pg_isready -h /tmp -p 5433; curl -s -m3 localhost:4001/readyz; echo
