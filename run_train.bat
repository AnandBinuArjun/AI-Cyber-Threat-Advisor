@echo off
echo Starting ML Training...
python ml\train.py > train_log.txt 2>&1
echo Done. Check train_log.txt for results.
dir ml\*.pkl
