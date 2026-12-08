"""The build VM's Python (~/.argonia/venv, which the game files check runs) imports what the made files' tools import.

2026-12-08 at 13b9669ea: trimesh was only in the art environment (out/newart/.venv); the banners and signs builds of
the game files check could not read their held models, and the check came out red."""


def test_the_made_files_tools_import_in_the_build_vms_python():
    import trimesh  # noqa: F401  pinned in infra/build-vm/studio-install.sh
    from tools.newart import held, material  # noqa: F401
