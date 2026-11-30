import csv
import gzip
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

import quack_rl.cli.main as cli_main
from quack_rl.cli.main import app
from quack_rl.record import read_games
from quack_rl.rules import load_ruleset
from quack_rl.tournament import (
    TournamentConfig,
    TournamentError,
    csv_columns,
    parse_sweep,
    validate,
    verify_sample,
)

CSV_COLUMNS = csv_columns(load_ruleset("v2.3"))
runner = CliRunner()
BOTS = "bot:topchip-draw30-pts3,bot:blackpurple-draw15-pts8,bot:random"
TRACEBACK = "Traceback (most recent call last)"


def tour(out: Path, *extra: str, bots: str = BOTS, games: str = "3"):
    return runner.invoke(
        app,
        ["tournament", "--rules", "v2.3", "--bots", bots, "--games", games, "--seed", "5", "--out", str(out), *extra],
    )


def runs(out: Path) -> list[Path]:
    return sorted(p for p in out.glob("*") if p.is_dir())


def read_rows(run: Path) -> list[dict]:
    with (run / "results.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_help_lists_every_input():
    result = runner.invoke(app, ["tournament", "--help"])
    assert result.exit_code == 0
    for option in (
        "--bots",
        "--games",
        "--seed",
        "--rules",
        "--set",
        "--sweep",
        "--workers",
        "--name",
        "--seat-check",
        "--keep-records",
        "--sample-size",
    ):
        assert option in result.output, option


def test_run_writes_config_and_results(tmp_path):
    result = tour(tmp_path, "--name", "demo", "--set", "shop.orange_1.price=9")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    assert run.name.endswith("-demo")
    config = json.loads((run / "config.json").read_text(encoding="utf-8"))
    assert config["bots"] == BOTS.split(",")
    assert config["games"] == 3 and config["seed"] == 5 and config["rules"] == "v2.3"
    assert config["overrides"] == {"shop.orange_1.price": "9"}
    assert config["sweep"] is None and config["workers"] == 1
    rows = read_rows(run)
    assert len(rows) == 3 * 3  # 3 pairings, 3 games each
    assert list(rows[0]) == CSV_COLUMNS
    assert {r["winner"] for r in rows} <= {"p1", "p2", "draw"}
    assert all(r["sweep_value"] == "" for r in rows)  # no sweep: the column is empty
    assert not (run / "records").exists()  # no records by default
    assert not (run / "report.txt").exists()
    row = rows[0]
    assert row["pairing"] == "topchip-draw30-pts3 vs blackpurple-draw15-pts8"
    assert (row["game"], row["seed"]) == ("0", "5")


def test_pairings_are_all_pairs_with_fixed_seats(tmp_path):
    assert tour(tmp_path, "--sweep", "draw_limit=20,40").exit_code == 0
    rows = read_rows(runs(tmp_path)[0])
    for value in ("20", "40"):
        pairings = {r["pairing"] for r in rows if r["sweep_value"] == value}
        assert len(pairings) == 3 * 2 // 2  # N*(N-1)/2 with N = 3
    firsts = {r["p1"] for r in rows}
    assert "random" in {r["p2"] for r in rows}
    assert "random" not in firsts  # seats are not swapped: the last bot is never on seat 1


def test_sweep_over_bot_parameter_rewrites_bot_names(tmp_path):
    assert tour(tmp_path, "--sweep", "points_round=2,5").exit_code == 0
    rows = read_rows(runs(tmp_path)[0])
    assert {r["sweep_value"] for r in rows} == {"2", "5"}
    for r in rows:
        if r["sweep_value"] == "5":
            assert r["p1"].endswith("-pts5")
        if r["p2"] != "random":
            assert r["p2"].endswith(f"-pts{r['sweep_value']}")


def test_sweep_over_ruleset_override_is_recorded_in_the_rows(tmp_path):
    result = tour(tmp_path, "--sweep", "shop.orange_1.price=6,9", "--keep-records")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    assert {r["sweep_value"] for r in read_rows(run)} == {"6", "9"}
    seen = set()
    for shard in (run / "records").glob("*.jsonl.gz"):
        for g in read_games(shard):
            seen.add(g.header.overrides["shop.orange_1.price"])
    assert seen == {"6", "9"}


def test_bad_sweep_values_are_rejected_without_a_run_folder(tmp_path):
    for sweep in ("shop.nope.price=1,2", "draw_limit=a,b", "draw_limit=30,200", "x", "draw_limit="):
        result = tour(tmp_path, "--sweep", sweep)
        assert result.exit_code != 0, sweep
        assert TRACEBACK not in result.output
    assert not list(tmp_path.glob("*"))


@pytest.mark.parametrize(
    "bots",
    ["bot:random", "bot:random,bot:random", "bot:random,bot:topchip-draw30-pts3,bot:random"],
)
def test_one_bot_or_repeated_bot_is_rejected_with_no_run_folder(tmp_path, bots):
    result = tour(tmp_path, bots=bots)
    assert result.exit_code != 0
    assert "Error:" in result.output and TRACEBACK not in result.output
    assert not list(tmp_path.glob("*"))


def test_unknown_or_human_bot_is_rejected(tmp_path):
    for bots in ("bot:random,human", "bot:random,bot:nonsense", "bot:random,random"):
        result = tour(tmp_path, bots=bots)
        assert result.exit_code != 0, bots
        assert TRACEBACK not in result.output
    assert not list(tmp_path.glob("*"))


def test_seat_check_has_one_marked_pairing_per_bot(tmp_path):
    result = tour(tmp_path, "--seat-check")
    assert result.exit_code == 0, result.output
    rows = read_rows(runs(tmp_path)[0])
    assert len(rows) == 3 * 3
    assert all(r["pairing"].startswith("seatcheck:") for r in rows)
    assert all(r["p1"] == r["p2"] for r in rows)
    assert len({r["pairing"] for r in rows}) == 3


def test_seat_check_allows_a_single_bot(tmp_path):
    assert tour(tmp_path, "--seat-check", bots="bot:random").exit_code == 0


def test_same_inputs_give_the_same_results_csv(tmp_path):
    assert tour(tmp_path / "a", "--sweep", "draw_limit=20,40").exit_code == 0
    assert tour(tmp_path / "b", "--sweep", "draw_limit=20,40").exit_code == 0
    (a,), (b,) = runs(tmp_path / "a"), runs(tmp_path / "b")
    assert (a / "results.csv").read_bytes() == (b / "results.csv").read_bytes()
    ca = json.loads((a / "config.json").read_text())
    cb = json.loads((b / "config.json").read_text())
    ca.pop("created_at"), cb.pop("created_at")
    assert ca == cb


def test_two_runs_in_one_folder_do_not_collide(tmp_path):
    assert tour(tmp_path, "--name", "x").exit_code == 0
    assert tour(tmp_path, "--name", "x").exit_code == 0
    assert len(runs(tmp_path)) == 2


def test_one_and_two_workers_give_byte_identical_results(tmp_path):
    assert tour(tmp_path / "w1", "--workers", "1", "--sweep", "points_round=2,6").exit_code == 0
    r2 = tour(tmp_path / "w2", "--workers", "2", "--sweep", "points_round=2,6")
    assert r2.exit_code == 0, r2.output
    (a,), (b,) = runs(tmp_path / "w1"), runs(tmp_path / "w2")
    assert (a / "results.csv").read_bytes() == (b / "results.csv").read_bytes()
    assert json.loads((b / "config.json").read_text())["workers"] == 2


def test_bad_workers_and_games_are_rejected(tmp_path):
    assert tour(tmp_path, "--workers", "0").exit_code != 0
    assert tour(tmp_path, games="0").exit_code != 0
    assert tour(tmp_path, "--name", "../x").exit_code != 0
    assert not list(tmp_path.glob("*"))


def test_sample_is_rebuilt_and_verified(tmp_path):
    result = tour(tmp_path, "--sample-size", "4")
    assert result.exit_code == 0, result.output
    assert "4 sampled games rebuilt from the seed: ok" in result.output


def test_sample_mismatch_exits_non_zero_and_names_the_game(tmp_path, monkeypatch):
    real = cli_main.write_run

    def tampered(config, out):
        run_dir, rows = real(config, out)
        for row in rows:  # change a stored result: every game is in the sample
            row["p1_points"] += 1
        return run_dir, rows

    monkeypatch.setattr(cli_main, "write_run", tampered)
    result = tour(tmp_path, "--sample-size", "100")
    assert result.exit_code == 1
    assert "MISMATCH game 0 (seed 5) of pairing" in result.output
    assert TRACEBACK not in result.output


def test_verify_sample_unit_reports_a_changed_row():
    config = TournamentConfig(bots=("bot:random", "bot:topchip-draw30-pts3"), games=2, seed=1)
    from quack_rl.tournament import run_games

    rows = run_games(config)
    assert verify_sample(config, rows) == []
    rows[1]["winner"] = "p2" if rows[1]["winner"] != "p2" else "p1"
    problems = verify_sample(config, rows)
    assert len(problems) == 1 and "game 1 (seed 2)" in problems[0]


def test_keep_records_writes_gzipped_shards_that_verify(tmp_path):
    result = tour(tmp_path, "--keep-records")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    shards = sorted((run / "records").glob("shard-*.jsonl.gz"))
    assert len(shards) == 3
    games = [g for s in shards for g in read_games(s)]
    assert len(games) == 9 and all(g.footer for g in games)
    good = runner.invoke(app, ["verify", str(shards[0]), "--seed-check"])
    assert good.exit_code == 0, good.output
    assert "3 games ok" in good.output


def test_verify_fails_on_a_shard_with_one_changed_byte(tmp_path):
    assert tour(tmp_path, "--keep-records").exit_code == 0
    shard = next((runs(tmp_path)[0] / "records").glob("shard-*.jsonl.gz"))
    data = bytearray(shard.read_bytes())
    data[len(data) // 2] ^= 0xFF
    shard.write_bytes(bytes(data))
    result = runner.invoke(app, ["verify", str(shard)])
    assert result.exit_code != 0
    assert TRACEBACK not in result.output
    assert result.exception is None or isinstance(result.exception, SystemExit)


def test_verify_fails_on_a_gzip_shard_with_a_changed_game_byte(tmp_path):
    assert tour(tmp_path, "--keep-records").exit_code == 0
    shard = next((runs(tmp_path)[0] / "records").glob("shard-*.jsonl.gz"))
    text = gzip.decompress(shard.read_bytes()).decode()
    changed = text.replace('"winner":"p1"', '"winner":"p2"', 1)
    if changed == text:
        changed = text.replace('"winner":"p2"', '"winner":"p1"', 1)
    shard.write_bytes(gzip.compress(changed.encode()))
    assert runner.invoke(app, ["verify", str(shard)]).exit_code != 0


def test_parse_sweep():
    assert parse_sweep("draw_limit=15,30").values == ("15", "30")
    for bad in ("", "a", "a=", "a=1,,2", "=1", "a=1,1"):
        with pytest.raises(TournamentError):
            parse_sweep(bad)


def test_validate_rejects_sweep_that_is_also_set():
    config = TournamentConfig(
        bots=("bot:random", "bot:topchip-draw30-pts3"),
        games=1,
        seed=0,
        overrides={"shop.orange_1.price": "9"},
        sweep=parse_sweep("shop.orange_1.price=6,7"),
    )
    with pytest.raises(TournamentError):
        validate(config)


def test_full_field_is_the_19_specs_in_order():
    from quack_rl.bots import parse_bot_name
    from quack_rl.tournament import field_specs

    specs = field_specs("full")
    expected = [
        f"bot:{strategy}-draw{limit}-pts{rnd}"
        for strategy in ("topchip", "spendmost", "blackpurple")
        for limit in (0, 20, 40)
        for rnd in (4, 6)
    ] + ["bot:random"]
    assert list(specs) == expected
    assert len(specs) == 19 and len(set(specs)) == 19
    assert specs[0] == "bot:topchip-draw0-pts4" and specs[17] == "bot:blackpurple-draw40-pts6"
    for spec in specs[:-1]:
        parse_bot_name(spec)


def _capture_config(monkeypatch):
    seen = {}

    def fake_write_run(config, out):
        seen["config"] = config
        raise TournamentError("stop here")

    monkeypatch.setattr(cli_main, "write_run", fake_write_run)
    return seen


def test_field_full_without_bots_expands_to_19_specs(monkeypatch, tmp_path):
    from quack_rl.tournament import field_specs

    seen = _capture_config(monkeypatch)
    runner.invoke(app, ["tournament", "--field", "full", "--out", str(tmp_path)])
    assert seen["config"].bots == field_specs("full")


def test_field_then_bots_adds_extra_bot_after_the_field(monkeypatch, tmp_path):
    seen = _capture_config(monkeypatch)
    runner.invoke(
        app,
        ["tournament", "--field", "full", "--bots", "bot:topchip-draw50-pts2"]
        + ["--out", str(tmp_path)],
    )
    bots = seen["config"].bots
    assert len(bots) == 20 and bots[-1] == "bot:topchip-draw50-pts2"
    assert bots[0] == "bot:topchip-draw0-pts4"


def test_field_with_a_bot_of_the_field_is_a_duplicate_error(tmp_path):
    result = runner.invoke(
        app,
        ["tournament", "--field", "full", "--bots", "bot:topchip-draw0-pts4"]
        + ["--out", str(tmp_path)],
    )
    assert result.exit_code == 2
    assert "Error:" in result.output and "the field lists a bot twice" in result.output
    assert TRACEBACK not in result.output
    assert not list(tmp_path.glob("*"))


def test_neither_field_nor_bots_is_an_error(tmp_path):
    result = runner.invoke(app, ["tournament", "--out", str(tmp_path)])
    assert result.exit_code == 2
    assert "Error:" in result.output and "--field" in result.output and "--bots" in result.output
    assert TRACEBACK not in result.output


def test_unknown_field_lists_known_names(tmp_path):
    result = runner.invoke(app, ["tournament", "--field", "nope", "--out", str(tmp_path)])
    assert result.exit_code == 2
    assert "Error:" in result.output and "full" in result.output
    assert TRACEBACK not in result.output
    assert not list(tmp_path.glob("*"))


def test_config_json_of_a_field_run_stores_the_specs(tmp_path):
    from quack_rl.tournament import field_specs, write_run

    run_dir, _ = write_run(
        TournamentConfig(bots=field_specs("full")[:2], games=1, seed=1, sample_size=0), tmp_path
    )
    config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    assert config["bots"] == list(field_specs("full")[:2])
    assert all(b.startswith("bot:") for b in config["bots"])


def test_help_documents_field():
    result = runner.invoke(app, ["tournament", "--help"])
    assert "--field" in result.output and "full" in result.output


def test_game_seed_is_unique_across_pairings_and_sweep_values(tmp_path):
    # 3 bots = 3 pairings, 2 sweep values, 3 games each
    assert tour(tmp_path, "--sweep", "points_round=2,6").exit_code == 0
    (run,) = runs(tmp_path)
    seeds = [row["seed"] for row in read_rows(run)]
    assert len(seeds) == 18
    assert len(set(seeds)) == len(seeds)


def test_game_seed_formula_is_stored_and_followed(tmp_path):
    from quack_rl.tournament import game_seed

    assert tour(tmp_path, "--sweep", "points_round=2,6").exit_code == 0
    (run,) = runs(tmp_path)
    config = json.loads((run / "config.json").read_text())
    assert "seed_scheme" in config
    rows = read_rows(run)
    # order of rows: sweep value, pairing, game; 3 pairings, 3 games
    expected = [game_seed(5, v, p, g, 3, 3) for v in range(2) for p in range(3) for g in range(3)]
    assert [int(r["seed"]) for r in rows] == expected


def test_seat_check_seeds_are_unique(tmp_path):
    assert tour(tmp_path, "--seat-check", "--sweep", "points_round=2,6").exit_code == 0
    (run,) = runs(tmp_path)
    seeds = [row["seed"] for row in read_rows(run)]
    assert len(seeds) == 18 and len(set(seeds)) == 18


def test_keep_records_with_new_seeds_pass_seed_check(tmp_path):
    assert tour(tmp_path, "--keep-records", "--sweep", "points_round=2,6").exit_code == 0
    (run,) = runs(tmp_path)
    for shard in sorted((run / "records").glob("*.jsonl.gz")):
        assert runner.invoke(app, ["verify", str(shard), "--seed-check"]).exit_code == 0


def _play(seed, p1="bot:topchip-draw30-pts3", p2="bot:random"):
    import io

    from quack_rl.rules import load_ruleset
    from quack_rl.simgame import play_sim_game

    rs = load_ruleset("v2.3")
    buf = io.StringIO()
    play_sim_game(rs, rules="v2.3", rounds=9, overrides={}, p1=p1, p2=p2, game_seed=seed, stream=buf)
    lines = [json.loads(x) for x in buf.getvalue().splitlines()]
    for line in lines:
        for key in ("game_id", "started_at", "finished_at"):
            line.pop(key, None)
    return lines


def test_same_seed_same_bots_give_the_same_record():
    assert _play(7) == _play(7)


def test_different_seeds_give_different_games():
    assert _play(7) != _play(8)


def test_results_csv_is_byte_identical_for_one_and_two_workers(tmp_path):
    assert tour(tmp_path / "w1", "--workers", "1", "--games", "2").exit_code == 0
    assert tour(tmp_path / "w2", "--workers", "2", "--games", "2").exit_code == 0
    (a,), (b,) = runs(tmp_path / "w1"), runs(tmp_path / "w2")
    assert (a / "results.csv").read_bytes() == (b / "results.csv").read_bytes()


# --- seats.parquet (issue #43) ---------------------------------------------------------------

TWO_BOTS = "bot:topchip-draw30-pts3,bot:blackpurple-draw15-pts8"


def _expected_schema(rounds: int, rules: str = "v2.3"):
    import pyarrow as pa

    from quack_rl.rules import load_ruleset

    rs = load_ruleset(rules)
    fields = [
        ("pairing", pa.string()),
        ("sweep_value", pa.string()),
        ("game", pa.int64()),
        ("seed", pa.int64()),
        ("seat", pa.string()),
        ("bot", pa.string()),
    ]
    fields += [(f"money_r{k}", pa.int64()) for k in range(1, rounds + 1)]
    fields += [(f"points_r{k}", pa.int64()) for k in range(1, rounds + 1)]
    fields += [(f"bag_{c.id}", pa.int64()) for c in rs.chips]
    fields.append(("rubies", pa.int64()))
    return pa.schema(fields)


def read_seats(run: Path):
    import pyarrow.parquet as pq

    return pq.read_table(run / "seats.parquet")


@pytest.mark.parametrize(
    "extra",
    [
        (),
        ("--keep-records",),
        ("--seat-check",),
        ("--sweep", "points_round=2,6"),
    ],
)
def test_every_run_writes_seats_parquet_with_the_schema(tmp_path, extra):
    result = tour(tmp_path, *extra, games="2")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    table = read_seats(run)
    assert table.schema.remove_metadata().equals(_expected_schema(9))
    assert table.schema.names == _expected_schema(9).names


def test_seats_has_two_rows_per_results_row(tmp_path):
    result = tour(tmp_path, "--sweep", "points_round=2,6", bots=TWO_BOTS, games="3")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    rows = read_rows(run)
    seats = read_seats(run).to_pylist()
    assert len(rows) == 6 and len(seats) == 2 * len(rows)
    for i, row in enumerate(rows):
        for j, seat in enumerate(("p1", "p2")):
            s = seats[2 * i + j]
            assert s["seat"] == seat
            assert s["pairing"] == row["pairing"]
            assert s["sweep_value"] == row["sweep_value"]
            assert s["game"] == int(row["game"]) and s["seed"] == int(row["seed"])
            assert s["bot"] == row[seat]


@pytest.mark.parametrize("rules", ["v2.3"])
@pytest.mark.parametrize("rounds", [3, 9])
def test_round_and_bag_columns_follow_rounds_and_rules(tmp_path, rules, rounds):
    result = tour(tmp_path, "--rules", rules, "--rounds", str(rounds), bots=TWO_BOTS, games="1")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    table = read_seats(run)
    assert table.schema.remove_metadata().equals(_expected_schema(rounds, rules))
    names = table.schema.names
    assert f"money_r{rounds}" in names and f"points_r{rounds}" in names
    assert f"money_r{rounds + 1}" not in names and f"points_r{rounds + 1}" not in names


def test_points_end_at_the_final_points_and_never_drop(tmp_path):
    assert tour(tmp_path, games="3").exit_code == 0
    (run,) = runs(tmp_path)
    rows = read_rows(run)
    seats = read_seats(run).to_pylist()
    for i, row in enumerate(rows):
        for j, seat in enumerate(("p1", "p2")):
            s = seats[2 * i + j]
            assert s["points_r9"] == int(row[f"{seat}_points"])
            for k in range(1, 9):
                assert s[f"points_r{k + 1}"] >= s[f"points_r{k}"]


def _first_recorded_game(run: Path):
    shard = sorted((run / "records").glob("shard-*.jsonl.gz"))[0]
    return next(iter(read_games(shard)))


def _seat_rows_of(run: Path, seed: int) -> dict[str, dict]:
    return {s["seat"]: s for s in read_seats(run).to_pylist() if s["seed"] == seed}


@pytest.mark.parametrize("rules", ["v2.3"])
def test_end_bag_matches_the_game_record(tmp_path, rules):
    from quack_rl.rules import load_ruleset

    rs = load_ruleset(rules)
    assert tour(tmp_path, "--keep-records", "--rules", rules, games="2").exit_code == 0
    (run,) = runs(tmp_path)
    game = _first_recorded_game(run)
    faces = {f.id: f for f in rs.die}
    expected = {seat: dict.fromkeys((c.id for c in rs.chips), 0) for seat in ("p1", "p2")}
    for seat in expected:
        for chip_id, n in rs.start_bag.items():
            expected[seat][chip_id] += n
    for step in game.steps:
        for event in step.events:
            if event["kind"] == "buy":
                item = rs.shop_item(event["item"])
                if item.kind == "chip":
                    expected[event["seat"]][item.chip] += 1
                elif item.kind == "remove_chip":
                    expected[event["seat"]][item.chip] -= 1
            elif event["kind"] == "die":
                face = faces[event["face"]]
                if face.kind == "chip":
                    expected[event["seat"]][face.chip] += 1
            elif event["kind"] == "card_remove_chip":  # card 14
                expected[event["seat"]][event["chip"]] -= 1
            elif event["kind"] in ("card_chip", "card_swap", "round_chip"):  # card 7, the round chip
                expected[event["seat"]][event["chip"]] += 1
    seats = _seat_rows_of(run, game.header.seed)
    for seat in ("p1", "p2"):
        got = {c.id: seats[seat][f"bag_{c.id}"] for c in rs.chips}
        assert got == expected[seat], seat


def test_rubies_column_is_last_and_equals_the_final_ruby_count():
    from quack_rl.engine import new_game
    from quack_rl.rules import load_ruleset
    from quack_rl.simgame import GameStats
    from quack_rl.tournament import seat_columns, seat_rows

    rs = load_ruleset("v2.3")
    assert seat_columns(rs)[-1] == "rubies"
    stats = GameStats()
    for seat in ("p1", "p2"):
        for k in range(1, rs.rounds + 1):
            stats.points[seat][k] = k
            stats.money[seat][k] = k
    final = new_game(rs)
    final.players["p1"].rubies = 3
    final.players["p2"].rubies = 0
    row = {"pairing": "a vs b", "p1": "a", "p2": "b", "game": 0, "seed": 1, "sweep_value": ""}
    p1, p2 = seat_rows(row, final, stats, rs)
    assert (p1["rubies"], p2["rubies"]) == (final.players["p1"].rubies, final.players["p2"].rubies)
    assert (p1["rubies"], p2["rubies"]) == (3, 0)


RUBY_TOTAL_EVENTS = (
    "ruby",
    "ruby_drop",
    "refill_flask",
    "card_swap",
    "round_end_bonus",
    "pot_round_end",
    "ruby_points",
)


def test_rubies_column_matches_the_ruby_events_of_the_game_record(tmp_path):
    assert tour(tmp_path, "--keep-records", games="6").exit_code == 0
    (run,) = runs(tmp_path)
    table = read_seats(run).to_pylist()
    checked = 0
    for shard in sorted((run / "records").glob("shard-*.jsonl.gz")):
        for game in read_games(shard):
            total = {"p1": 0, "p2": 0}
            for step in game.steps:
                for e in step.events:
                    if e["kind"] in RUBY_TOTAL_EVENTS:
                        total[e["seat"]] = e["total"]  # every event that changes rubies carries the balance
                    if e["kind"] == "ruby_points":
                        checked += e["rubies"] > 0
            for s in table:
                if s["seed"] == game.header.seed:
                    # v2.3 (issue #202): the rubies become points at game end, so the column is 0
                    assert s["rubies"] == total[s["seat"]] == 0
    assert checked, "no seat had a ruby to turn into points in 6 games"


def test_money_matches_the_money_events_of_the_game_record(tmp_path):
    assert tour(tmp_path, "--keep-records", games="2").exit_code == 0
    (run,) = runs(tmp_path)
    game = _first_recorded_game(run)
    money: dict[tuple[str, int], int] = {}
    for step in game.steps:
        for event in step.events:
            # v2.3: a seat that explodes takes money or points; the others get the table money
            if event["kind"] in ("money", "take_money"):
                money[(event["seat"], step.round)] = event["amount"]
    assert money
    seats = _seat_rows_of(run, game.header.seed)
    for (seat, k), amount in money.items():
        assert seats[seat][f"money_r{k}"] == amount, (seat, k)


def test_no_money_or_points_value_is_missing(tmp_path):
    assert tour(tmp_path, "--sweep", "points_round=2,6", games="2").exit_code == 0
    (run,) = runs(tmp_path)
    table = read_seats(run)
    columns = [n for n in table.schema.names if n.startswith(("money_r", "points_r"))]
    assert len(columns) == 18
    for name in columns:
        assert table.column(name).null_count == 0, name


def test_a_missing_round_value_raises_and_never_fills():
    from quack_rl.simgame import GameStats
    from quack_rl.tournament import SeatsError, seat_rows

    stats = GameStats()
    for seat in ("p1", "p2"):
        for k in (1, 2, 3):
            stats.points[seat][k] = k
        for k in (1, 3):  # round 2 money is missing
            stats.money[seat][k] = 5
    from quack_rl.engine import new_game
    from quack_rl.rules import load_ruleset, with_rounds

    rs = with_rounds(load_ruleset("v2.3"), 3)
    final = new_game(rs)
    task_row = {"pairing": "a vs b", "p1": "a", "p2": "b", "game": 0, "seed": 1, "sweep_value": ""}
    with pytest.raises(SeatsError, match="money_r2"):
        seat_rows(task_row, final, stats, rs)


def test_seats_parquet_is_equal_for_one_and_two_workers(tmp_path):
    assert tour(tmp_path / "w1", "--workers", "1", "--games", "2").exit_code == 0
    assert tour(tmp_path / "w2", "--workers", "2", "--games", "2").exit_code == 0
    (a,), (b,) = runs(tmp_path / "w1"), runs(tmp_path / "w2")
    ta, tb = read_seats(a), read_seats(b)
    assert ta.equals(tb, check_metadata=True)
    for name in ("game_id", "started_at", "finished_at"):
        assert name not in ta.schema.names


def test_small_field_is_the_13_specs_in_order():
    from quack_rl.bots import parse_bot_name
    from quack_rl.tournament import field_specs

    specs = field_specs("small")
    expected = [
        f"bot:{strategy}-draw{limit}-pts{rnd}"
        for strategy in ("topchip", "spendmost", "blackpurple")
        for limit in (10, 20)
        for rnd in (4, 6)
    ] + ["bot:random"]
    assert list(specs) == expected
    assert len(specs) == 13
    assert specs[0] == "bot:topchip-draw10-pts4" and specs[11] == "bot:blackpurple-draw20-pts6"
    for spec in specs[:-1]:
        parse_bot_name(spec)


def test_unknown_field_error_lists_full_and_small():
    from quack_rl.tournament import field_specs

    with pytest.raises(TournamentError) as e:
        field_specs("nope")
    assert "full" in str(e.value) and "small" in str(e.value)


def test_help_names_the_small_field():
    result = runner.invoke(app, ["tournament", "--help"])
    text = " ".join(result.output.replace("│", " ").split())  # the help box wraps lines
    assert "small" in text and "13 bots" in text and "19 bots" in text


def test_small_field_run_has_78_pairings(tmp_path):
    result = runner.invoke(
        app,
        [
            "tournament",
            "--field",
            "small",
            "--games",
            "1",
            "--workers",
            "1",
            "--sample-size",
            "0",
            "--out",
            str(tmp_path),
        ],
    )
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    assert len(read_rows(run)) == 78
    assert read_seats(run).num_rows == 156


def test_report_works_on_a_run_with_seats_parquet(tmp_path):
    assert tour(tmp_path, games="2").exit_code == 0
    (run,) = runs(tmp_path)
    assert (run / "seats.parquet").exists()
    result = runner.invoke(app, ["report", str(run)])
    assert result.exit_code == 0, result.output


def test_results_csv_columns_are_unchanged(tmp_path):
    assert tour(tmp_path, games="1").exit_code == 0
    (run,) = runs(tmp_path)
    with (run / "results.csv").open(encoding="utf-8", newline="") as f:
        header = next(csv.reader(f))
    assert header == CSV_COLUMNS


def test_cli_and_worker_modules_do_not_import_pyarrow():
    import subprocess
    import sys

    code = (
        "import sys, quack_rl.cli.main, quack_rl.tournament, quack_rl.simgame; "
        "print('pyarrow' in sys.modules)"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"


def test_v2_3_tournament_runs_and_header_comes_from_the_ruleset(tmp_path):
    bots = "bot:spendmost-draw20-pts4,bot:topchip-draw30-pts1,bot:random"
    result = tour(tmp_path, "--rules", "v2.3", bots=bots, games="50")
    assert result.exit_code == 0, result.output
    assert TRACEBACK not in result.output
    (run,) = runs(tmp_path)
    with (run / "results.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        n_rows = sum(1 for _ in reader)
    assert header == csv_columns(load_ruleset("v2.3"))
    assert header == CSV_COLUMNS
    assert n_rows == 3 * 50
    assert (run / "seats.parquet").exists()
    report = runner.invoke(app, ["report", str(run)])
    assert report.exit_code == 0, report.output


# --vs and --swap-seats (#276)

VS = "bot:topchip-draw20-pts6,bot:spendmost-draw20-pts6"


def test_help_lists_vs_and_swap_seats():
    result = runner.invoke(app, ["tournament", "--help"])
    assert result.exit_code == 0
    assert "--vs" in result.output and "--swap-seats" in result.output


def test_vs_plays_each_bot_against_each_vs_spec_in_order(tmp_path):
    result = tour(tmp_path, "--vs", VS, bots="bot:random,bot:blackpurple-draw15-pts8", games="2")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    rows = read_rows(run)
    pairings = list(dict.fromkeys(r["pairing"] for r in rows))
    assert pairings == [
        "random vs topchip-draw20-pts6",
        "random vs spendmost-draw20-pts6",
        "blackpurple-draw15-pts8 vs topchip-draw20-pts6",
        "blackpurple-draw15-pts8 vs spendmost-draw20-pts6",
    ]
    assert len(rows) == 4 * 2
    for r in rows:  # no swap: the --bots spec sits at p1
        assert f"{r['p1']} vs {r['p2']}" == r["pairing"]
    config = json.loads((run / "config.json").read_text())
    assert config["vs"] == VS.split(",")
    assert config["swap_seats"] is False


def test_vs_accepts_a_repeated_option_and_one_bots_spec(tmp_path):
    vs = VS.split(",")
    result = tour(tmp_path, "--vs", vs[0], "--vs", vs[1], bots="bot:random", games="1")
    assert result.exit_code == 0, result.output
    rows = read_rows(runs(tmp_path)[0])
    assert [r["pairing"] for r in rows] == [
        "random vs topchip-draw20-pts6",
        "random vs spendmost-draw20-pts6",
    ]


def test_vs_seeds_follow_game_seed_with_the_cross_pairing_index(tmp_path):
    from quack_rl.tournament import game_seed

    result = tour(tmp_path, "--vs", VS, bots="bot:random,bot:blackpurple-draw15-pts8", games="3")
    assert result.exit_code == 0, result.output
    rows = read_rows(runs(tmp_path)[0])
    expected = [game_seed(5, 0, p, g, 4, 3) for p in range(4) for g in range(3)]
    assert [int(r["seed"]) for r in rows] == expected


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        (("--vs", "bot:random,bot:topchip-draw20-pts6"), "both"),
        (("--vs", VS, "--seat-check"), "--seat-check"),
        (("--vs", VS, "--sweep", "draw_limit=20,40"), "--sweep"),
    ],
)
def test_vs_error_cases_exit_2_with_no_run_folder(tmp_path, extra, message):
    result = tour(tmp_path, *extra, bots="bot:random")
    assert result.exit_code == 2, result.output
    assert "Error:" in result.output and message in result.output
    assert TRACEBACK not in result.output
    assert not list(tmp_path.glob("*"))


def test_swap_seats_swaps_odd_games(tmp_path):
    result = tour(tmp_path, "--vs", "bot:topchip-draw20-pts6", "--swap-seats", bots="bot:random", games="4")
    assert result.exit_code == 0, result.output
    (run,) = runs(tmp_path)
    rows = read_rows(run)
    assert [(r["game"], r["p1"], r["p2"]) for r in rows] == [
        ("0", "random", "topchip-draw20-pts6"),
        ("1", "topchip-draw20-pts6", "random"),
        ("2", "random", "topchip-draw20-pts6"),
        ("3", "topchip-draw20-pts6", "random"),
    ]
    assert {r["pairing"] for r in rows} == {"random vs topchip-draw20-pts6"}
    import pyarrow.parquet as pq

    seats = pq.read_table(run / "seats.parquet").to_pylist()
    assert [(s["game"], s["seat"], s["bot"]) for s in seats] == [
        (0, "p1", "random"), (0, "p2", "topchip-draw20-pts6"),
        (1, "p1", "topchip-draw20-pts6"), (1, "p2", "random"),
        (2, "p1", "random"), (2, "p2", "topchip-draw20-pts6"),
        (3, "p1", "topchip-draw20-pts6"), (3, "p2", "random"),
    ]
    assert {s["pairing"] for s in seats} == {"random vs topchip-draw20-pts6"}
    assert json.loads((run / "config.json").read_text())["swap_seats"] is True


def test_swap_seats_works_in_a_round_robin_too(tmp_path):
    assert tour(tmp_path, "--swap-seats", games="2").exit_code == 0
    rows = read_rows(runs(tmp_path)[0])
    for r in rows:
        a, b = r["pairing"].split(" vs ")
        assert (r["p1"], r["p2"]) == ((a, b) if r["game"] == "0" else (b, a))


def test_swapped_games_rebuild_from_the_seed(tmp_path):
    result = tour(
        tmp_path, "--vs", VS, "--swap-seats", "--sample-size", "8", "--keep-records",
        bots="bot:random", games="4",
    )
    assert result.exit_code == 0, result.output
    assert "8 sampled games rebuilt from the seed: ok" in result.output
    (run,) = runs(tmp_path)
    for shard in sorted((run / "records").glob("shard-*.jsonl.gz")):
        good = runner.invoke(app, ["verify", str(shard), "--seed-check"])
        assert good.exit_code == 0 and "4 games ok" in good.output, good.output


def test_verify_sample_catches_a_swapped_row_with_wrong_seats():
    from quack_rl.tournament import run_games

    config = TournamentConfig(
        bots=("bot:random",), vs=("bot:topchip-draw20-pts6",), swap_seats=True, games=4,
        seed=5, sample_size=4,
    )
    rows = run_games(config)
    assert [r["p1"] for r in rows] == ["random", "topchip-draw20-pts6"] * 2
    assert verify_sample(config, rows) == []
    rows[1] = dict(rows[1], p1=rows[1]["p2"], p2=rows[1]["p1"])  # undo the swap of game 1
    problems = verify_sample(config, rows)
    assert len(problems) == 1 and "game 1" in problems[0]


# --- verify step checks seats.parquet (issue #49) ---------------------------------------------


def _tamper_seats(monkeypatch, change):
    """Monkeypatch write_run so that `change(list of seat dicts)` edits seats.parquet on disk."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    real = cli_main.write_run

    def tampered(config, out):
        run_dir, rows = real(config, out)
        path = run_dir / "seats.parquet"
        table = pq.read_table(path)
        seat_dicts = table.to_pylist()
        change(seat_dicts)
        pq.write_table(pa.Table.from_pylist(seat_dicts, schema=table.schema), path)
        return run_dir, rows

    monkeypatch.setattr(cli_main, "write_run", tampered)


def test_changed_seat_value_exits_non_zero_and_names_the_game(tmp_path, monkeypatch):
    def change(seat_dicts):
        seat_dicts[0]["money_r1"] += 1  # game 0 (seed 5), seat p1

    _tamper_seats(monkeypatch, change)
    result = tour(tmp_path, "--sample-size", "100")
    assert result.exit_code == 1, result.output
    assert "MISMATCH game 0 (seed 5) of pairing" in result.output
    assert "seats.parquet" in result.output
    assert "1 sampled games do not match" in result.output
    assert TRACEBACK not in result.output


def test_removed_seat_rows_of_one_game_fail_and_name_that_game(tmp_path, monkeypatch):
    def change(seat_dicts):
        seat_dicts[:] = [s for s in seat_dicts if s["seed"] != 6]

    _tamper_seats(monkeypatch, change)
    result = tour(tmp_path, "--sample-size", "100")
    assert result.exit_code == 1, result.output
    assert "MISMATCH game 1 (seed 6) of pairing" in result.output
    assert "seats.parquet" in result.output
    assert "1 sampled games do not match" in result.output
    assert TRACEBACK not in result.output


@pytest.mark.parametrize(
    "change",
    [
        lambda s: s.pop(1),  # one row left for game 0
        lambda s: s.insert(2, dict(s[1])),  # three rows for game 0
        lambda s: s[1].update(seat="p1"),  # two p1 rows, no p2 row for game 0
    ],
    ids=["one-row", "three-rows", "no-p2-row"],
)
def test_wrong_seat_row_count_or_seats_is_reported(tmp_path, monkeypatch, change):
    _tamper_seats(monkeypatch, change)
    result = tour(tmp_path, "--sample-size", "100")
    assert result.exit_code == 1, result.output
    assert "MISMATCH game 0 (seed 5) of pairing" in result.output
    assert "seats.parquet" in result.output
    assert TRACEBACK not in result.output


def test_seat_mismatch_at_a_sweep_value_names_the_sweep_value(tmp_path, monkeypatch):
    def change(seat_dicts):
        last = seat_dicts[-1]
        last["rubies"] += 1

    _tamper_seats(monkeypatch, change)
    result = tour(tmp_path, "--sweep", "draw_limit=20,40", "--sample-size", "100")
    assert result.exit_code == 1, result.output
    assert "at sweep value 40" in result.output
    assert "seats.parquet" in result.output
    assert TRACEBACK not in result.output


@pytest.mark.parametrize(
    "extra",
    [
        ("--vs", "bot:random", "--swap-seats"),
        ("--sweep", "draw_limit=20,40"),
    ],
    ids=["vs-swap-seats", "sweep"],
)
def test_clean_runs_pass_the_seat_check(tmp_path, extra):
    result = tour(tmp_path, *extra, "--sample-size", "100", bots=TWO_BOTS, games="4")
    assert result.exit_code == 0, result.output
    assert "sampled games rebuilt from the seed: ok" in result.output


def test_verify_sample_unit_reads_seats_parquet(tmp_path):
    import pyarrow.parquet as pq

    from quack_rl.tournament import write_run

    config = TournamentConfig(bots=("bot:random", "bot:topchip-draw30-pts3"), games=2, seed=1)
    run_dir, rows = write_run(config, tmp_path)
    seats = run_dir / "seats.parquet"
    assert verify_sample(config, rows, seats) == []
    table = pq.read_table(seats)
    pq.write_table(table.slice(0, 2), seats)  # game 1 (seed 2) has no rows left
    problems = verify_sample(config, rows, seats)
    assert len(problems) == 1 and problems[0].startswith("game 1 (seed 2) of pairing")
    assert "seats.parquet" in problems[0]
