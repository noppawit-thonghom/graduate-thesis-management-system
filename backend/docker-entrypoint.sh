#!/bin/sh
set -e

echo "Running db.create_all() + seed (idempotent)..."
python seed.py

exec "$@"
