"""The stream's display on the play machine (infra/gpu-box/vdd-install.ps1, vdd-boot.ps1; owner #131, 2026-12-27: "Yes to
the driver"): only the checked driver and publisher, off again on a fault, and never a stop for the update."""
import re
from pathlib import Path

G = Path(__file__).resolve().parents[2] / "infra" / "gpu-box"
INSTALL, BOOT = (G / "vdd-install.ps1").read_text(), (G / "vdd-boot.ps1").read_text()
DEPLOY, SETUP = (G / "places_deploy.sh").read_text(), (G / "setup.ps1").read_text()


def test_the_file_and_its_signer_are_checked_before_the_publisher_is_trusted():
    main = INSTALL[INSTALL.index("$began = $false"):]
    order = [main.index(k) for k in ("Get-Checked $Url", "Get-AuthenticodeSignature", "-ne $Signer", "$began = $true",
                                     "$store.Add(", "--create-device-node")]
    assert order == sorted(order)
    assert len(re.search(r"\$Sha = '([0-9a-f]+)'", INSTALL).group(1)) == 64
    assert INSTALL.count("$store.Add(") == 1 and "'Root'" not in INSTALL   # that publisher, and no root authority


def test_a_fault_takes_off_all_that_was_put_on():
    off = INSTALL[INSTALL.index("function Remove-Vdd"):INSTALL.index("$began = $false")]
    for part in ("Unregister-ScheduledTask", "/remove-device", "/delete-driver", "TrustedPublisher", "C:\\VirtualDisplayDriver",
                 "Copy-Item $Kept $Conf", "Enable-ScheduledTask -TaskName argonia-display"):
        assert part in off
    assert "Remove-Vdd" in INSTALL[INSTALL.rindex("} catch {"):]


def test_it_never_stops_an_update_and_runs_last():
    assert INSTALL.rstrip().endswith("exit 0") and not re.search(r"exit [1-9]", INSTALL)
    fn = DEPLOY[DEPLOY.index("lay_display() {"):DEPLOY.index('lay_step display "$lay_key"')]
    alone = (G / "stream_display.sh").read_text()
    assert "stream_display.sh" in fn and "|| true" in fn
    assert "timeout 900" in alone and alone.index('streaming') < alone.index('"$run" put')
    assert DEPLOY.index('lay_step record "$lay_key"') < DEPLOY.index('lay_step display "$lay_key"') < DEPLOY.index('echo "PLACES DEPLOY OK"')
    assert "vdd-install.ps1" in SETUP


def test_the_driver_is_given_no_more_modes_than_windows_takes():
    """259 modes (37 sizes at 60 and at six rates for all) left the display with no monitor in the update of 2026-12-27."""
    asp = [float(x) for x in re.search(r"\$aspects = ([\d., ]+?)\s+#", BOOT).group(1).split(",")]
    wide = [int(x) for x in re.search(r"\$widths = ([\d, ]+)", BOOT).group(1).split(",")]
    sizes = {(w, round(w / a / 2) * 2) for a in asp for w in wide}
    sizes = {(w, h) for w, h in sizes if h >= 720 and w * h <= 2560 * 1600 * 1.4} | {(1920, 1080)}
    assert "SelectSingleNode('global')" in BOOT and "RemoveChild($g)" in BOOT   # so one mode a size
    assert len(sizes) <= 60   # about 90 is the most that has been seen to work (the driver's issues 254 and 355)


def test_a_failure_is_explained_before_it_is_taken_off():
    end = INSTALL[INSTALL.rindex("} catch {\n  $why"):]
    assert end.index("Show-Said") < end.index("Remove-Vdd")


def test_the_proof_reads_back_the_unfolded_size_and_the_machines_own_output():
    assert "2340 / 2160" in BOOT and "Get-CurrentMode" in BOOT and "own output takes no picture" in BOOT
    # the size is chosen as the stream's own step chooses it
    budget = "$_.Hz -ge 59 -and $_.W * $_.H -le 2560 * 1600 * 1.4"
    assert budget in BOOT and budget in (G / "sunshine-prep.ps1").read_text()
    # the loaded grid holds a size of that shape within the stream's budget
    sizes = [(w, round(w / 1.083 / 2) * 2) for w in (1600, 1920, 2240, 2560)]
    assert any(w * h <= 2560 * 1600 * 1.4 and abs(w / h / (2340 / 2160) - 1) < 0.01 for w, h in sizes) and "1.083" in BOOT


def test_the_proof_goes_back_to_the_machines_own_output_the_way_a_fault_does():
    """The second run (2026-12-27) had the virtual display at 2240x2068 and was taken off, because the machine's own output
    was tried with the virtual display still on: no fault goes back that way."""
    back = BOOT[BOOT.index("function Set-OwnOutput"):BOOT.index("function Start-Vdd")]
    assert back.index("Disable-PnpDevice") < back.index("display.ps1 pin") < back.index("ListDevices()") < back.index("throw")
    fall = BOOT[BOOT.index("} catch {\n  $said"):]
    assert "Set-OwnOutput" in fall and "finally { Restart-Service SunshineService }" in fall
    proof = BOOT[BOOT.index("$own = 'proven before'"):BOOT.index("# Sunshine captures this display")]
    order = [proof.index(k) for k in ("Set-Shape $vdd $best.W $best.H", "$own = Set-OwnOutput", "$vdd = Start-Vdd",
                                      "Set-Shape $vdd 1920 1080")]
    assert order == sorted(order) and proof.count("Set-Shape") == 2   # the virtual display is the only one it ever sizes
