

def test_a_job_running_past_twenty_minutes_is_owed_a_challenge():
    import importlib.util
    import pathlib
    spec = importlib.util.spec_from_file_location(
        "tick_readings_long", pathlib.Path(__file__).resolve().parents[2] / "tooling" / "tick_readings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    owed = mod.long_jobs("np-replay4 running 92m, log quiet 11m\nquick running 3m, log quiet 0m\nold done rc=0\n")
    assert len(owed) == 1 and "np-replay4" in owed[0] and "92 min" in owed[0]
    assert mod.long_jobs("edge running 20m, log quiet 0m") and not mod.long_jobs("edge running 19m, log quiet 0m")
