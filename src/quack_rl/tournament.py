"""Tournament: every pair of a bot field plays, optionally for each value of one sweep.

With `vs`, each spec of the field plays each `vs` spec instead (no other pairings). With
`swap_seats`, game g with odd g of every pairing has its two specs swapped.

Seed scheme: every game has its own seed, a pure function of the run seed, the sweep value index
v (0 without a sweep), the pairing index p inside that sweep value (with `vs`: the index of the
cross pairing) and the game index g:

    game_seed = run_seed + (v * pairings_per_value + p) * games + g

So no two games of a run share a seed. The `seed` column of results.csv holds it, and config.json
holds the scheme in `seed_scheme`. The chance source uses the game seed, and the bot seats use
2 * game_seed + 1 and 2 * game_seed + 2 (see `play_sim_game`).
"""

import csv
import gzip
import io
import json
import multiprocessing
import random
import re
import tempfile
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime
from pathlib import Path
from typing import Any

from quack_rl import __version__
from quack_rl.bots import STRATEGIES, bot_name, parse_bot_name
from quack_rl.cli.seats import check_seat
from quack_rl.engine import GameState
from quack_rl.record import berlin_iso, berlin_stamp, read_games, verify_game, verify_seed
from quack_rl.rl.agents import AGENT_PREFIX, checked_manifest
from quack_rl.rules import Ruleset, apply_overrides, load_ruleset, with_rounds
from quack_rl.simgame import GameStats, play_sim_game

BOT_SWEEPS = ("draw_limit", "points_round")
FIELD_DRAW_LIMITS = (0, 20, 40)
FIELD_POINTS_ROUNDS = (4, 6)
FIELD_STRATEGIES = tuple(STRATEGIES)  # topchip, spendmost, blackpurple
FIELD_EXTRA = "bot:random"
SMALL_DRAW_LIMITS = (10, 20)
SMALL_POINTS_ROUNDS = (4, 6)
FIELDS = ("full", "small")
SEATS_FILE = "seats.parquet"
SEATS_KEY_COLUMNS = ("pairing", "sweep_value", "game", "seed", "seat", "bot")
BASE_COLUMNS: list[str] = [
    "pairing",
    "p1",
    "p2",
    "game",
    "seed",
    "sweep_value",
    "winner",
    "p1_points",
    "p2_points",
    "p1_explosions",
    "p2_explosions",
]


def csv_columns(rs: Ruleset) -> list[str]:
    """Columns of results.csv: the base ones, then purchases per shop item, then draws."""
    buys = [f"{seat}_buy_{item.id}" for seat in ("p1", "p2") for item in rs.shop]
    return [*BASE_COLUMNS, *buys, "p1_draws", "p2_draws"]


CSV_COLUMNS: list[str] = csv_columns(load_ruleset("v2.3"))
SEED_SCHEME = (
    "game_seed = run_seed + (sweep_value_index * pairings_per_value + pairing_index) * games"
    " + game_index"
)
SEAT_CHECK_PREFIX = "seatcheck:"
DEFAULT_SAMPLE_SIZE = 20
_NAME_OK = re.compile(r"[A-Za-z0-9._-]+")


class TournamentError(ValueError):
    """The inputs of a tournament are not valid."""


class SeatsError(RuntimeError):
    """A value of seats.parquet is missing. Never filled in: the run stops."""


@dataclass(frozen=True)
class Sweep:
    param: str
    values: tuple[str, ...]


@dataclass(frozen=True)
class TournamentConfig:
    bots: tuple[str, ...]  # seat specs, `bot:<name>` or `agent:<name>`
    games: int  # games per pairing
    seed: int
    rules: str = "v2.3"
    rounds: int = 9
    overrides: dict[str, str] = field(default_factory=dict)
    sweep: Sweep | None = None
    workers: int = 1
    seat_check: bool = False
    keep_records: bool = False
    sample_size: int = DEFAULT_SAMPLE_SIZE
    name: str = "run"
    vs: tuple[str, ...] = ()  # with specs: each of `bots` against each of these only
    swap_seats: bool = False  # odd games of every pairing have the two specs swapped


@dataclass(frozen=True)
class _Task:
    index: int
    pairing: str
    p1: str
    p2: str
    sweep_value: str  # "" without a sweep
    value_index: int = 0
    pairing_index: int = 0  # inside the sweep value
    pairings_per_value: int = 1


def game_seed(
    run_seed: int, value_index: int, pairing_index: int, game: int, pairings: int, games: int
) -> int:
    """Seed of one game, see the module docstring."""
    return run_seed + (value_index * pairings + pairing_index) * games + game


def parse_sweep(text: str) -> Sweep:
    """`param=a,b,...` into a Sweep."""
    param, sep, raw = text.partition("=")
    values = tuple(v.strip() for v in raw.split(",")) if sep else ()
    if not param or not values or any(not v for v in values):
        raise TournamentError(f"--sweep needs param=value1,value2,..., got {text!r}")
    if len(set(values)) != len(values):
        raise TournamentError(f"--sweep {param!r} lists a value twice")
    return Sweep(param, values)


def _label(spec: str) -> str:
    """The name of a seat in the result rows: a bot spec without `bot:`, an agent spec as is."""
    return spec.removeprefix("bot:")


def _spec_of(label: str) -> str:
    """The seat spec of a name in the result rows (the inverse of `_label`)."""
    return label if label.startswith(AGENT_PREFIX) else "bot:" + label


def _spec_for(spec: str, sweep: Sweep | None, value: str) -> str:
    """The seat spec a bot plays with at one sweep value. An agent seat stays unchanged."""
    if (
        sweep is None
        or sweep.param not in BOT_SWEEPS
        or spec == "bot:random"
        or spec.startswith(AGENT_PREFIX)
    ):
        return spec
    strategy, draw_limit, points_round = parse_bot_name(spec)
    if sweep.param == "draw_limit":
        draw_limit = int(value)
    else:
        points_round = int(value)
    new = bot_name(strategy, draw_limit, points_round)
    parse_bot_name(new)  # a value out of range is an error before any run
    return "bot:" + new


def _rules_for(config: TournamentConfig, value: str):
    """The ruleset of one sweep value."""
    rs = with_rounds(load_ruleset(config.rules), config.rounds)
    return apply_overrides(rs, _overrides_for(config, value))


def _overrides_for(config: TournamentConfig, value: str) -> dict[str, str]:
    sweep = config.sweep
    if sweep is None or sweep.param in BOT_SWEEPS:
        return dict(config.overrides)
    return {**config.overrides, sweep.param: value}


def field_specs(name: str) -> tuple[str, ...]:
    """The seat specs of a named field. Raises TournamentError on an unknown name."""
    if name == "full":
        limits, rounds = FIELD_DRAW_LIMITS, FIELD_POINTS_ROUNDS
    elif name == "small":
        limits, rounds = SMALL_DRAW_LIMITS, SMALL_POINTS_ROUNDS
    else:
        raise TournamentError(f"unknown field {name!r} (known fields: {', '.join(FIELDS)})")
    specs = [
        "bot:" + bot_name(strategy, limit, rnd)
        for strategy in FIELD_STRATEGIES
        for limit in limits
        for rnd in rounds
    ]
    return (*specs, FIELD_EXTRA)


def validate(config: TournamentConfig) -> None:
    """Check every input. Raises TournamentError; nothing is written."""
    if config.games < 1:
        raise TournamentError(f"games per pairing must be at least 1, got {config.games}")
    if config.workers < 1:
        raise TournamentError(f"workers must be at least 1, got {config.workers}")
    if config.rounds < 1:
        raise TournamentError(f"rounds must be at least 1, got {config.rounds}")
    if config.sample_size < 0:
        raise TournamentError(f"sample size must not be negative, got {config.sample_size}")
    if not _NAME_OK.fullmatch(config.name):
        raise TournamentError(f"run name {config.name!r} may only use letters, digits, . _ -")
    if config.vs:
        if config.seat_check:
            raise TournamentError("--vs cannot be combined with --seat-check")
        if config.sweep is not None:
            raise TournamentError("--vs cannot be combined with --sweep")
        both = [spec for spec in config.vs if spec in config.bots]
        if both:
            raise TournamentError(
                f"{', '.join(both)} is in both the field (--bots/--field) and --vs"
            )
        if len(set(config.vs)) != len(config.vs):
            raise TournamentError("--vs lists a spec twice")
    for spec in (*config.bots, *config.vs):
        if not spec.startswith(("bot:", AGENT_PREFIX)):
            raise TournamentError(
                f"bot {spec!r} must be a seat spec (bot:random, bot:<name>, agent:<name>)"
            )
        try:
            check_seat(spec)
        except ValueError as e:
            raise TournamentError(str(e)) from e
    if len(set(config.bots)) != len(config.bots):
        raise TournamentError("the field lists a bot twice")
    if len(config.bots) < (1 if config.seat_check or config.vs else 2):
        raise TournamentError(
            "a tournament needs at least 2 different bots (one bot is only the seat check)"
        )
    sweep = config.sweep
    if sweep is not None:
        if sweep.param in config.overrides:
            raise TournamentError(f"{sweep.param!r} is both swept and given with --set")
        if sweep.param in BOT_SWEEPS:
            for value in sweep.values:
                if not value.isdigit():
                    raise TournamentError(f"sweep {sweep.param}: {value!r} is not a whole number")
    try:
        load_ruleset(config.rules)
        for value in sweep.values if sweep else ("",):
            _rules_for(config, value)
            for spec in config.bots:
                _spec_for(spec, sweep, value)
        _agent_manifests(config)
    except ValueError as e:
        raise TournamentError(str(e)) from e


def _agent_manifests(config: TournamentConfig) -> dict[str, dict[str, Any]]:
    """The manifest of each agent seat, by seat spec. Raises AgentError for a bad agent."""
    rs = _rules_for(config, config.sweep.values[0] if config.sweep else "")
    return {
        spec: checked_manifest(spec.removeprefix(AGENT_PREFIX), rs).model_dump()
        for spec in (*config.bots, *config.vs)
        if spec.startswith(AGENT_PREFIX)
    }


def _tasks(config: TournamentConfig) -> list[_Task]:
    sweep = config.sweep
    values = sweep.values if sweep else ("",)
    tasks: list[_Task] = []
    for value_index, value in enumerate(values):
        specs = [_spec_for(s, sweep, value) for s in config.bots]
        if config.seat_check:
            pairs = [(s, s) for s in specs]
        elif config.vs:
            pairs = [(a, b) for a in specs for b in config.vs]
        else:
            pairs = [
                (specs[i], specs[j]) for i in range(len(specs)) for j in range(i + 1, len(specs))
            ]
        for pairing_index, (p1, p2) in enumerate(pairs):
            a, b = _label(p1), _label(p2)
            label = f"{SEAT_CHECK_PREFIX}{a}" if config.seat_check else f"{a} vs {b}"
            tasks.append(
                _Task(len(tasks), label, p1, p2, value, value_index, pairing_index, len(pairs))
            )
    return tasks


def _row(
    task: _Task,
    game: int,
    seed: int,
    final,
    explosions: dict[str, int],
    stats: GameStats,
    rs: Ruleset,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "pairing": task.pairing,
        "p1": _label(task.p1),
        "p2": _label(task.p2),
        "game": game,
        "seed": seed,
        "sweep_value": task.sweep_value,
        "winner": final.winner or "?",
        "p1_points": final.players["p1"].points,
        "p2_points": final.players["p2"].points,
        "p1_explosions": explosions["p1"],
        "p2_explosions": explosions["p2"],
    }
    for seat in ("p1", "p2"):
        for item in rs.shop:
            row[f"{seat}_buy_{item.id}"] = stats.buys[seat][item.id]
    row["p1_draws"] = stats.draws["p1"]
    row["p2_draws"] = stats.draws["p2"]
    return row


def seat_columns(rs: Ruleset) -> list[str]:
    """Columns of seats.parquet, in order (see the README section on the run folder)."""
    rounds = range(1, rs.rounds + 1)
    return [
        *SEATS_KEY_COLUMNS,
        *(f"money_r{k}" for k in rounds),
        *(f"points_r{k}" for k in rounds),
        *(f"bag_{c.id}" for c in rs.chips),
        "rubies",
    ]


def seat_rows(
    row: dict[str, Any], final: GameState, stats: GameStats, rs: Ruleset
) -> list[dict[str, Any]]:
    """The two seats.parquet rows (p1, then p2) of one results.csv row.

    Raises SeatsError when a money or points value of a round is missing; no value is filled in.
    """
    out: list[dict[str, Any]] = []
    for seat in ("p1", "p2"):
        seat_row: dict[str, Any] = {
            "pairing": row["pairing"],
            "sweep_value": row["sweep_value"],
            "game": row["game"],
            "seed": row["seed"],
            "seat": seat,
            "bot": row[seat],
        }
        for prefix, values in (("money", stats.money[seat]), ("points", stats.points[seat])):
            for k in range(1, rs.rounds + 1):
                if k not in values:
                    raise SeatsError(
                        f"{prefix}_r{k} of seat {seat} is missing in game {row['game']} "
                        f"(seed {row['seed']}) of pairing {row['pairing']!r}"
                    )
                seat_row[f"{prefix}_r{k}"] = values[k]
        player = final.players[seat]
        for chip in rs.chips:
            seat_row[f"bag_{chip.id}"] = player.owned(chip.id)
        seat_row["rubies"] = player.rubies
        out.append(seat_row)
    return out


def write_seats_parquet(path: Path, rows: Sequence[dict[str, Any]], rs: Ruleset) -> None:
    """Write seats.parquet with pyarrow (imported here only, in the main process)."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    columns = seat_columns(rs)
    strings = {"pairing", "sweep_value", "seat", "bot"}
    schema = pa.schema([(c, pa.string() if c in strings else pa.int64()) for c in columns])
    table = pa.Table.from_pydict({c: [r[c] for r in rows] for c in columns}, schema=schema)
    pq.write_table(table, path, compression="zstd")


_Played = tuple[list[dict[str, Any]], list[dict[str, Any]]]


def _seated(config: TournamentConfig, task: _Task, game: int) -> _Task:
    """The task with the real seats of one game: with `swap_seats`, odd games swap p1 and p2."""
    if config.swap_seats and game % 2 == 1:
        return replace(task, p1=task.p2, p2=task.p1)
    return task


def _play_task(args: tuple[TournamentConfig, _Task, str | None]) -> _Played:
    """Play all games of one pairing (runs in a worker). Optionally write a gzipped shard.

    Returns the results.csv rows and the seats.parquet rows of the pairing.
    """
    config, task, records_dir = args
    rs = _rules_for(config, task.sweep_value)
    overrides = _overrides_for(config, task.sweep_value)
    rows: list[dict[str, Any]] = []
    seats: list[dict[str, Any]] = []
    shard = (
        gzip.open(
            Path(records_dir) / f"shard-{task.index + 1:04d}.jsonl.gz", "wt", encoding="utf-8"
        )
        if records_dir
        else None
    )
    try:
        for i in range(config.games):
            seed = game_seed(
                config.seed,
                task.value_index,
                task.pairing_index,
                i,
                task.pairings_per_value,
                config.games,
            )
            seated = _seated(config, task, i)
            final, explosions, stats = play_sim_game(
                rs,
                rules=config.rules,
                rounds=config.rounds,
                overrides=overrides,
                p1=seated.p1,
                p2=seated.p2,
                game_seed=seed,
                stream=shard,
            )
            row = _row(seated, i, seed, final, explosions, stats, rs)
            rows.append(row)
            seats.extend(seat_rows(row, final, stats, rs))
    finally:
        if shard is not None:
            shard.close()
    return rows, seats


def play_all(config: TournamentConfig, records_dir: Path | None = None) -> _Played:
    """Play every pairing. Returns the results.csv rows in a fixed order (sweep value, pairing,
    game) and the seats.parquet rows in the same order (p1, then p2 inside a game)."""
    tasks = _tasks(config)
    jobs = [(config, t, str(records_dir) if records_dir else None) for t in tasks]
    if config.workers == 1 or len(jobs) == 1:
        per_task = [_play_task(j) for j in jobs]
    else:
        ctx = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(max_workers=config.workers, mp_context=ctx) as pool:
            per_task = list(pool.map(_play_task, jobs))
    rows = [row for task_rows, _ in per_task for row in task_rows]
    seats = [row for _, task_seats in per_task for row in task_seats]
    return rows, seats


def run_games(config: TournamentConfig, records_dir: Path | None = None) -> list[dict[str, Any]]:
    """Play every pairing and return the results.csv rows (see `play_all`)."""
    return play_all(config, records_dir)[0]


def results_csv(rows: Sequence[dict[str, Any]], columns: Sequence[str] | None = None) -> str:
    """The results.csv text. The header is the keys of the first row (they come from the
    ruleset of the run); with no rows it is `columns`, or the v1 columns."""
    out = io.StringIO()
    fieldnames = list(rows[0]) if rows else list(columns or CSV_COLUMNS)
    writer = csv.DictWriter(out, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def _config_json(config: TournamentConfig, created_at: str) -> str:
    data = asdict(config)
    data["bots"] = list(config.bots)
    data["vs"] = list(config.vs)
    data["agents"] = _agent_manifests(config)
    data["seed_scheme"] = SEED_SCHEME
    data["engine_version"] = __version__
    data["created_at"] = created_at
    return json.dumps(data, indent=2) + "\n"


def new_run_dir(root: Path, name: str, now: datetime | None = None) -> Path:
    base = f"{berlin_stamp(now)}-{name}"
    folder = root / base
    n = 1
    while True:
        try:
            folder.mkdir(parents=True, exist_ok=False)
            return folder
        except FileExistsError:
            n += 1
            folder = root / f"{base}-{n}"


def sample_rows(config: TournamentConfig, total: int) -> list[int]:
    """Indexes of the rows to rebuild and verify, drawn from the run seed."""
    k = min(config.sample_size, total)
    return sorted(random.Random(config.seed).sample(range(total), k))


def _read_sample_seats(
    path: Path, seeds: Sequence[int]
) -> tuple[dict[int, list[dict[str, Any]]], str | None]:
    """The seats.parquet rows of the given game seeds, by seed, read with pyarrow (imported here
    only). Only these seeds are read, not the whole file. Returns an error text instead of
    raising when the file cannot be read."""
    import pyarrow.parquet as pq

    by_seed: dict[int, list[dict[str, Any]]] = {seed: [] for seed in seeds}
    if not seeds:
        return by_seed, None
    try:
        table = pq.read_table(path, filters=[("seed", "in", list(seeds))])
    except Exception as e:  # a missing or broken file is a problem of every sampled game
        return by_seed, f"{SEATS_FILE} could not be read ({type(e).__name__}: {e})"
    for seat_row in table.to_pylist():
        by_seed.setdefault(seat_row.get("seed"), []).append(seat_row)
    return by_seed, None


def _seat_problem(
    stored: Sequence[dict[str, Any]], expected: Sequence[dict[str, Any]]
) -> str | None:
    """Compare the stored seats.parquet rows of one game with the rows of its rebuild."""
    seats = sorted(str(r.get("seat")) for r in stored)
    if seats != ["p1", "p2"]:
        return (
            f"{SEATS_FILE} has {len(stored)} rows for this game with seats {seats}, "
            "expected one p1 row and one p2 row"
        )
    by_seat = {r["seat"]: r for r in stored}
    bad = [e["seat"] for e in expected if by_seat[e["seat"]] != e]
    if bad:
        return f"the {SEATS_FILE} row of seat {', '.join(bad)} differs from the rebuilt game"
    return None


def verify_sample(
    config: TournamentConfig, rows: Sequence[dict[str, Any]], seats_path: Path | None = None
) -> list[str]:
    """Rebuild a random sample of games from the seed. Returns one problem text per bad game.

    With `seats_path`, the seats.parquet rows of each sampled game (p1 and p2) are also compared
    with the seat rows of the rebuilt game.
    """
    problems: list[str] = []
    sample = sample_rows(config, len(rows))
    seats_by_seed: dict[int, list[dict[str, Any]]] = {}
    seats_error: str | None = None
    if seats_path is not None:
        seats_by_seed, seats_error = _read_sample_seats(
            seats_path, sorted({rows[i]["seed"] for i in sample})
        )
    for index in sample:
        row = rows[index]
        where = f"game {row['game']} (seed {row['seed']}) of pairing {row['pairing']!r}"
        if row["sweep_value"]:
            where += f" at sweep value {row['sweep_value']}"
        value = row["sweep_value"]
        rs = _rules_for(config, value)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "game.jsonl"
            with path.open("w", encoding="utf-8") as f:
                final, explosions, stats = play_sim_game(
                    rs,
                    rules=config.rules,
                    rounds=config.rounds,
                    overrides=_overrides_for(config, value),
                    p1=_spec_of(row["p1"]),
                    p2=_spec_of(row["p2"]),
                    game_seed=row["seed"],
                    stream=f,
                )
            (game,) = read_games(path)
        task = _Task(0, row["pairing"], _spec_of(row["p1"]), _spec_of(row["p2"]), value)
        rebuilt = _row(task, row["game"], row["seed"], final, explosions, stats, rs)
        found: list[str] = []
        if rebuilt != row:
            found.append("the stored result differs from the rebuilt game")
        else:
            found.extend(verify_game(game) or verify_seed(game))
        if seats_path is not None:
            if seats_error is not None:
                found.append(seats_error)
            else:
                try:
                    expected = seat_rows(rebuilt, final, stats, rs)
                except SeatsError as e:
                    found.append(f"{SEATS_FILE} rows cannot be rebuilt: {e}")
                else:
                    seat_problem = _seat_problem(seats_by_seed.get(row["seed"], []), expected)
                    if seat_problem:
                        found.append(seat_problem)
        if found:
            problems.append(f"{where}: {'; '.join(found)}")
    return problems


def write_run(config: TournamentConfig, out: Path) -> tuple[Path, list[dict[str, Any]]]:
    """Validate, play and write config.json, results.csv and seats.parquet.

    Returns the folder and the results.csv rows.
    """
    validate(config)
    run_dir = new_run_dir(out, config.name)
    (run_dir / "config.json").write_text(_config_json(config, berlin_iso()), encoding="utf-8")
    records_dir: Path | None = None
    if config.keep_records:
        records_dir = run_dir / "records"
        records_dir.mkdir()
    rows, seats = play_all(config, records_dir)
    (run_dir / "results.csv").write_text(results_csv(rows), encoding="utf-8", newline="")
    first_value = config.sweep.values[0] if config.sweep else ""
    write_seats_parquet(run_dir / SEATS_FILE, seats, _rules_for(config, first_value))
    return run_dir, rows
