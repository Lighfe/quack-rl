"""scripts/run_s12_s15.sh writes one log line per run (#337).

The script runs in a copy of the repo layout under tmp_path, with stubs for `systemd-run`,
`systemctl` and `git` on PATH, so no training runs.
"""

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_s12_s15.sh"

# systemd-run stub: drop the systemd options up to the command (/usr/bin/time), read the
# `-o <file>` of /usr/bin/time, write a fake time report there, and exit with STUB_EXIT
# for the config named in STUB_FAIL_CONFIG (else 0).
SYSTEMD_RUN = r"""#!/usr/bin/env bash
while [ "$#" -gt 0 ] && [ "$1" != /usr/bin/time ]; do shift; done
shift  # /usr/bin/time
timefile=""
while [ "$#" -gt 0 ]; do
    case "$1" in
        -o) timefile=$2; shift 2 ;;
        -v) shift ;;
        *) break ;;
    esac
done
cat > "$timefile" <<EOF
	Maximum resident set size (kbytes): 4242
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:01.00
EOF
echo "$*" >> "$STUB_CALLS"
if [ -n "${STUB_FAIL_CONFIG:-}" ] && [[ " $* " == *" $STUB_FAIL_CONFIG "* ]]; then
    exit 3
fi
exit 0
"""

STUBS = {
    "systemd-run": SYSTEMD_RUN,
    "systemctl": "#!/usr/bin/env bash\nexit 0\n",
    "git": "#!/usr/bin/env bash\necho abc1234\n",
}


def _setup(tmp_path: Path) -> tuple[Path, dict]:
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(SCRIPT, repo / "scripts" / SCRIPT.name)
    for k in range(4):
        d = repo / "data" / "experiments" / "B2" / f"seed{k}"
        d.mkdir(parents=True)
        (d / "model.pt").write_bytes(b"")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in STUBS.items():
        p = bin_dir / name
        p.write_text(body)
        p.chmod(p.stat().st_mode | stat.S_IXUSR)
    env = dict(os.environ)
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["STUB_CALLS"] = str(tmp_path / "calls.txt")
    env.pop("LOG", None)
    env.pop("PPO_MEM_MAX", None)
    return repo, env


def _run(repo: Path, env: dict, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(repo / "scripts" / SCRIPT.name), *args],
        env=env, capture_output=True, text=True, timeout=120,
    )


def _run_lines(repo: Path) -> list[str]:
    log = (repo / "data" / "experiments" / "run_s12_s15.log").read_text().splitlines()
    return [line for line in log if line.startswith(("S12:", "S13:", "S14:", "S15:"))]


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_one_log_line_per_run_with_all_fields(tmp_path):
    repo, env = _setup(tmp_path)
    result = _run(repo, env, "--skip-trial")
    assert result.returncode == 0, result.stderr

    lines = _run_lines(repo)
    assert [line.split(":", 1)[0] for line in lines] == ["S12", "S13", "S14", "S15"]
    for line in lines:
        assert "start 20" in line
        assert "end 20" in line
        assert "exit code 0" in line
        assert "wall 0:01.00" in line
        assert "peak RSS (largest process) 4242 kB" in line
        assert "peak memory (whole run)" in line


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_failed_run_has_one_line_and_stops(tmp_path):
    repo, env = _setup(tmp_path)
    env["STUB_FAIL_CONFIG"] = "experiments/S13.json"
    result = _run(repo, env, "--skip-trial")
    assert result.returncode == 3

    lines = _run_lines(repo)
    assert [line.split(":", 1)[0] for line in lines] == ["S12", "S13"]
    assert "exit code 3" in lines[1]
    assert "start 20" in lines[1] and "end 20" in lines[1]
    calls = (tmp_path / "calls.txt").read_text()
    assert "S14.json" not in calls and "S15.json" not in calls
