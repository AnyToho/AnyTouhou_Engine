cd /home/claude/w/plant; for r in 0 1 2 3 4; do node detect.js $1/x$r/raw.bin $1/found$r.json; done; node score.js $1 0 1 2 3 4
