import cloud_sessions as S

NOW = 1798257600.0      # 2026-12-26 04:00:00Z


def _at(oid, at):
    return {"oid": oid, "committedDate": f"2026-12-26T{at}:00Z"}


def _got(exports, *prs):
    return {"refs": {"nodes": [{"name": n, "target": t} for n, t in exports.items()]}, "pullRequests": {"nodes": list(prs)}}


def _pr(n, branch, head, *said):
    return {"number": n, "headRefName": branch, "headRef": {"target": head}, "comments": {"nodes": [{"createdAt": f"2026-12-26T{at}:00Z", "body": b} for at, b in said]}}


def test_a_sessions_export_and_newest_comment_are_said_as_github_has_them():
    """26 December 2026: Ysan's export was pushed at 02:44Z and the reading said for two ticks that it had not moved: it read a
    checkout's last fetch."""
    got = _got({"ysan": _at("9eae8960aa", "03:30"), "thorn": _at("5cda0060aa", "03:12")},
               _pr(10, "build/ysan", _at("12821fa0aa", "01:00"), ("02:44", "[ysan-interior] **The head is closed**"), ("02:50", "[lead] taken in")))
    row, = S.rows(got, NOW)
    assert "export/ysan 9eae8960 30 min ago" in row and "own comment 76 min ago" in row and "[lead] taken in" in row
    assert "QUIET" not in row and "thorn" not in row          # its export moved half an hour ago: it is not quiet


def test_a_session_nothing_of_which_moved_is_quiet_and_reads_as_the_tick_reads_it():
    import tick_close as C
    row, = S.rows(_got({}, _pr(3, "build/tsonac-exterior", _at("a04d833baa", "02:00"))), NOW)
    assert C.cloud(row) == [row] and C.key("cloud", row) == "3 tsonac-exterior" and "QUIET 120 min" in row


def test_each_branch_finds_its_own_exports():
    names = ["thorn", "thorn-rooms", "coldbrine", "marshgate", "fort-thornmoth", "fort-thornmoth-rooms", "gideon-rooms", "teel-fen"]
    for branch, want in (("build/thorn-exterior", ["thorn"]), ("build/thorn-interior", ["thorn-rooms"]), ("build/coldbrine-marshgate", ["coldbrine", "marshgate"]),
                         ("build/fort-thornmoth", ["fort-thornmoth", "fort-thornmoth-rooms"]), ("build/gideon-interior", ["gideon-rooms"]),
                         ("build/teel-fen", ["teel-fen"]), ("build/highwater", [])):
        assert S.exports_of(branch, names) == want, branch


def test_a_session_that_said_it_is_finished_is_never_owed_again_until_someone_asks_it_more():
    """Teel-Fen's was printed as quiet and still owed at every hour of the night of 26 December 2026."""
    import tick_close as C
    end = ("01:00", "**Finished: nothing owed.** Branch f701b7a6")
    done, = S.rows(_got({}, _pr(13, "build/teel-fen", _at("f701b7a6aa", "00:58"), end)), NOW)
    assert done.endswith("FINISHED") and C.cloud(done) == []
    asked, = S.rows(_got({}, _pr(13, "build/teel-fen", _at("f701b7a6aa", "00:58"), end, ("01:30", "[lead] one more: the pier"))), NOW)
    pushed, = S.rows(_got({}, _pr(13, "build/teel-fen", _at("aaaaaaaaaa", "02:40"), end)), NOW)
    assert "QUIET" in asked and "QUIET" in pushed
