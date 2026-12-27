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
    assert "timeout " in fn and "return 0" in fn
    assert DEPLOY.index('lay_step record "$lay_key"') < DEPLOY.index('lay_step display "$lay_key"') < DEPLOY.index('echo "PLACES DEPLOY OK"')
    assert "vdd-install.ps1" in SETUP


def test_the_proof_reads_back_the_unfolded_size_and_the_machines_own_output():
    assert "2340 / 2160" in BOOT and "Get-CurrentMode" in BOOT and "own output takes no picture" in BOOT
    fall = BOOT[BOOT.index("} catch {\n  $said"):]
    assert "Disable-PnpDevice" in fall and "display.ps1 pin" in fall
    # the size is chosen as the stream's own step chooses it
    budget = "$_.Hz -ge 59 -and $_.W * $_.H -le 2560 * 1600 * 1.4"
    assert budget in BOOT and budget in (G / "sunshine-prep.ps1").read_text()
    # the loaded grid holds a size of that shape within the stream's budget
    sizes = [(w, round(w / 1.083 / 2) * 2) for w in (1600, 1920, 2240, 2560)]
    assert any(w * h <= 2560 * 1600 * 1.4 and abs(w / h / (2340 / 2160) - 1) < 0.01 for w, h in sizes) and "1.083" in BOOT
