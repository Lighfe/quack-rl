#!/usr/bin/env bash
# Run screening 6, the arms S12, S13, S14, S15 (S11 with one change each, seeds 0-3).
#
# Steps, one after another; the script stops at the first run that fails:
#   1. Trial: S12 with all 4 seeds, 8,192 steps, to /tmp/quack-trial-s12. It checks that the
#      8 processes (4 trainings, 4 evaluators) fit the memory cap: if the peak memory of the
#      whole run is above 85% of PPO_MEM_MAX, the script stops before the full runs.
#   2. S12, S13, S14, S15 in full, to data/experiments.
#
# Usage: scripts/run_s12_s15.sh [--skip-trial] [--resume]
#
#   --skip-trial  skip step 1
#   --resume      passed through to scripts/run_experiment.py for the trial and the full runs
#
# Environment: PPO_MEM_MAX (default 6G) sets the MemoryMax of the systemd scope around each run
# (the cap is for the whole run, all its processes together); LOG (default
# data/experiments/run_s12_s15.log).
#
# The log gets one line per run, written when the run ends: name, start and end (UTC), exit
# code, wall time, peak RSS of the largest process (/usr/bin/time -v), the peak memory of the
# whole run (memory.peak of its scope, read every 5 s), git commit, MemoryMax and arguments.
set -euo pipefail

cd "$(dirname "$0")/.."

TRIAL_OUT=/tmp/quack-trial-s12
OUT=data/experiments
TRIAL_STEPS=8192
PPO_MEM_MAX=${PPO_MEM_MAX:-6G}
LOG=${LOG:-data/experiments/run_s12_s15.log}

skip_trial=0
resume=()
for arg in "$@"; do
    case "$arg" in
        --skip-trial) skip_trial=1 ;;
        --resume) resume=(--resume) ;;
        -h|--help) sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "unknown argument: $arg" >&2; exit 2 ;;
    esac
done

mkdir -p "$(dirname "$LOG")"

log() {
    echo "$*" | tee -a "$LOG"
}

# poll_peak <unit> <file>: write memory.peak of the scope <unit> to <file> every 5 s while
# the scope exists.
poll_peak() {
    local unit=$1 out=$2 cg="" i
    for i in $(seq 1 120); do
        cg=$(systemctl --user show -p ControlGroup --value "$unit" 2>/dev/null || true)
        [ -n "$cg" ] && break
        sleep 0.5
    done
    [ -n "$cg" ] || return 0
    local f=/sys/fs/cgroup$cg/memory.peak
    while [ -r "$f" ]; do
        cat "$f" > "$out.tmp" 2>/dev/null && mv "$out.tmp" "$out"
        sleep 5
    done
}

LAST_SCOPE_PEAK=""

# run_one <name> <MemoryMax> <run_experiment.py arguments...>
run_one() {
    local name=$1 cap=$2
    shift 2
    local unit="quack-run-$$-$RANDOM.scope"
    local timefile peakfile start end code peak wall scope_peak poller
    timefile=$(mktemp)
    peakfile=$(mktemp)
    local head
    head=$(git rev-parse --short HEAD)
    start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    # Progress on the terminal only; the log gets the one line per run after the run.
    echo "$name: started $start, git $head, MemoryMax $cap, args: $*"
    poll_peak "$unit" "$peakfile" &
    poller=$!
    set +e
    systemd-run --user --scope --unit="$unit" -p MemoryMax="$cap" -p MemorySwapMax=0 \
        /usr/bin/time -v -o "$timefile" \
        uv run --group rl python scripts/run_experiment.py "$@"
    code=$?
    set -e
    end=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    kill "$poller" 2>/dev/null || true
    wait "$poller" 2>/dev/null || true
    peak=$(sed -n 's/^[[:space:]]*Maximum resident set size (kbytes): //p' "$timefile")
    wall=$(sed -n 's/^[[:space:]]*Elapsed (wall clock) time (h:mm:ss or m:ss): //p' "$timefile")
    scope_peak=$(cat "$peakfile" 2>/dev/null || true)
    rm -f "$timefile" "$peakfile" "$peakfile.tmp"
    LAST_SCOPE_PEAK=$scope_peak
    local scope_text=unknown
    [ -n "$scope_peak" ] && scope_text="$((scope_peak / 1024)) kB"
    log "$name: start $start, end $end, exit code $code, wall ${wall:-unknown}," \
        "peak RSS (largest process) ${peak:-unknown} kB, peak memory (whole run) $scope_text," \
        "git $head, MemoryMax $cap, args: $*"
    if [ "$code" -ne 0 ]; then
        log "$name failed (exit code $code); stopping"
        exit "$code"
    fi
}

for k in 0 1 2 3; do
    if [ ! -f "$OUT/B2/seed$k/model.pt" ]; then
        log "$OUT/B2/seed$k/model.pt is missing: PPO seed $k cannot start; stopping"
        exit 1
    fi
done

# 1. Trial of S12 with all 4 seeds
if [ "$skip_trial" -eq 0 ]; then
    run_one "S12 trial (seeds 0-3, $TRIAL_STEPS steps)" "$PPO_MEM_MAX" \
        --config experiments/S12.json --out "$TRIAL_OUT" --steps "$TRIAL_STEPS" --threads 1 \
        "${resume[@]}"
    cap_bytes=$(numfmt --from=iec "$PPO_MEM_MAX")
    if [ -z "$LAST_SCOPE_PEAK" ]; then
        log "S12 trial: peak memory of the whole run unknown; stopping"
        exit 1
    fi
    if [ "$LAST_SCOPE_PEAK" -gt $((cap_bytes * 85 / 100)) ]; then
        log "S12 trial: peak memory $((LAST_SCOPE_PEAK / 1024)) kB is above 85% of" \
            "PPO_MEM_MAX $PPO_MEM_MAX; stopping before the full runs"
        exit 1
    fi
    log "S12 trial: peak memory $((LAST_SCOPE_PEAK / 1024)) kB, 85% of PPO_MEM_MAX" \
        "$PPO_MEM_MAX is $((cap_bytes * 85 / 100 / 1024)) kB"
else
    log "S12 trial: skipped (--skip-trial)"
fi

# 2. The full runs
for id in S12 S13 S14 S15; do
    run_one "$id" "$PPO_MEM_MAX" \
        --config "experiments/$id.json" --out "$OUT" --threads 1 "${resume[@]}"
done
log "S12, S13, S14, S15: all done"
