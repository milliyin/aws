#!/usr/bin/env sh
set -eu
python3 lab.py export "${1:-serverless-crud}"
