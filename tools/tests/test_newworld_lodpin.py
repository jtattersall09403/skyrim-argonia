from tools.newworld.world import lodpin

A = "ab" * 32


def test_both_copies_the_pinned_file_pass():
    assert lodpin.pinned(A[:16], A, A.upper()) is None


def test_a_moved_local_file_or_an_old_machine_copy_fails():
    assert "local" in lodpin.pinned(A[:16], "cd" * 32, A)
    assert "machine" in lodpin.pinned(A[:16], A, "")


def test_a_short_or_bad_pin_fails():
    assert "not a sha256" in lodpin.pinned("abc", A, A)


def test_the_command_hashes_the_local_file(tmp_path):
    import hashlib
    f = tmp_path / "w.esm"
    f.write_bytes(b"x")
    h = hashlib.sha256(b"x").hexdigest()
    assert lodpin.main(["--want", h[:16], "--local", str(f), "--machine", h]) == 0
    assert lodpin.main(["--want", h[:16], "--local", str(f), "--machine", "00" * 32]) == 1
