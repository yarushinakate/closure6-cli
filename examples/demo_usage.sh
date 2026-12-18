#!/usr/bin/env bash
set -e

echo "=== Демонстрация работы closure6-cli ==="
python main.py -i data/input.json -o data/output.json --mode process --category еда --discount 10 -v
python main.py -i data/input.json --mode analyze --discount 10
python main.py -i data/input.json --mode stats
