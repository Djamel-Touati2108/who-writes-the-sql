#!/bin/bash
# Start Postgres (port 5433, socket /tmp) and the Cube server if they are not running.
pg_isready -h /tmp -p 5433 -q || su pgrun -c "/usr/lib/postgresql/16/bin/pg_ctl -D /home/claude/exp1/pgdata -l /tmp/pglog/pg.log -o '-p 5433 -k /tmp' start" >/dev/null 2>&1
mkdir -p /tmp/pglog; chown pgrun /tmp/pglog
for i in 1 2 3 4 5; do pg_isready -h /tmp -p 5433 -q && break; sleep 2; done
if ! curl -s -m3 localhost:4000/readyz | grep -q HEALTH; then
  cd /home/claude/exp1/cube && (nohup node index.js > /tmp/cube_run.log 2>&1 &)
  for i in $(seq 1 30); do curl -s -m3 localhost:4000/readyz | grep -q HEALTH && break; sleep 2; done
fi
pg_isready -h /tmp -p 5433; curl -s -m3 localhost:4000/readyz; echo
