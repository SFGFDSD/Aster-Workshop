#!/usr/bin/env python3
"""Check the Aster 0.11.0 guide and the 0.10.1 and 0.10.0 samples. No boot, network, or guest writes.

Default: Python 3.11+, Pillow. --image: additionally numpy, libsndfile,
soundfile and ffmpeg. Only use trusted, pristine lab data and a clean VDI.
Checks consistency, not the origin of a document or the fact a VM ran.
"""
from pathlib import Path
import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import json
import re
import subprocess
import sys
import zlib
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/0.10.0"
LAB = ROOT / "lab"
FILES = ROOT / "browser"
FIRST = "Fold 窗沿\n测试中文"
THREE = FIRST + "\na20"


def need(value, reason):
    if not value:
        raise ValueError(str(reason))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def data(name):
    return json.loads((DATA / name).read_text(encoding="utf8"))


def verify(folder, manifest, strict):
    listing = set()
    for row in (folder / manifest).read_text(encoding="utf-8").splitlines():
        value, name = row.split("  ", 1)
        p = folder / name
        need(p.is_relative_to(folder) and p.resolve() == p and p.is_file(), name)
        need(name not in listing and re.fullmatch(r"[0-9a-f]{64}", value) and sha(p) == value, name)
        listing.add(name)
    if strict:
        actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
        need(listing | {manifest} == actual, "unexpected or missing result file")
    print(manifest, len(listing), "files")


def browser():
    parts, lines = [], []
    for name in ("2.jpg", "10.jpg"):
        p = FILES / "图 片" / name
        b = p.read_bytes()
        parts.append(dict(name=name, mime="image/jpeg", bytes=len(b), sha256=sha(p)))
        lines.append(f"{name} {len(b)} {zlib.crc32(b):08x}\n")
    many = ("mode=many\ncount=2\n" + "".join(lines)).encode()
    one = ("mode=one\ncount=1\n" + lines[1]).encode()
    old = ("mode=many\ncount=1\n" + lines[0]).encode()
    need((len(many), len(one), len(old)) == (61, 39, 39) and old != one, "controls")
    for sub in ("tab", "app"):
        p = FILES / "records" / sub
        need((p / "Pair.txt").read_bytes() == old, "dev.2 negative: " + sub)
        need((p / "1-Pair.txt").read_bytes() == one, "dev.2 control: " + sub)
    for d in [FILES / "expected", *(DATA / "browser" / n for n in
                                    ("tab", "app", "tab-button", "app-button"))]:
        need((d / "Pair.txt").read_bytes() == many, d)
        need((d / "1-Pair.txt").read_bytes() == one, d)
    post = data("browser/received.json")
    need(post == [dict(method="POST", type="multipart/form-data", body_bytes=23746,
                       parts=parts)], "server receipt")
    print("JPEG lengths, CRC32, eight exact guest files, two old controls and server digest table OK")


def displays():
    notes = data("display/session.json")
    want = ["1537x873", "2560x1440", "1537x873", "1920x1080", "1280x800"]
    for k in ("qt", "scan", "desktop"):
        need(notes[k] == want, k)
    for n, size in enumerate(["1280x800", *want[:2], *want[3:]], 1):
        with Image.open(DATA / f"display/{n:02}.png") as im:
            need(im.format == "PNG" and im.size == tuple(map(int, size.split("x"))), n)
            im.verify()
    geom = data("display/geometry.json")
    need(geom["applied"] == want and geom["hints"] == want[:3] + ["1856x1045"] + want[3:], "hints")
    need(geom["absolute_pointer"] and len(geom["clicks"]) == 8 and
         geom["outside"] == [[2504, 1273], [2504, 1273]], "absolute events")
    for event in geom["clicks"]:
        x, y = event["x11"]
        ox, oy = geom["guest_origin"]
        need(event["guest"] == [x - ox, y - oy], "coordinate mapping")
    need([x["enabled"] for x in geom["sharing_actions"]] == [True, False, True, False]
         and not geom["initial_guest_sharing"] and geom["successful_connections"] == 2
         and geom["normal_shutdown"] and geom["gui_exit"] == 0, "session switches")
    qemu = (DATA / "display/Viewport.txt").read_text(encoding="ascii").splitlines()
    need([line.split() for line in qemu[-2:]] == [["2560x1440"] * 2, ["1280x800"] * 2],
         "QEMU page / screen report")
    for f, dims in (("qemu-full", (2560, 1440)), ("qemu-split", (1920, 1080))):
        with Image.open(DATA / "display" / (f + ".png")) as screen:
            need(screen.size == dims, f)
            screen.verify()
    expect = {"db.txt": "no", "link.txt": THREE, "off.txt": "ok", "back.txt": "Restarted 已重开"}
    need(notes["files"] == expect and notes["host"] == [
        "Guest disabled", THREE, "Guest closed", expect["back.txt"]], "Notes / host mismatch")
    need(notes["s5"] and not notes["warp"] and notes["generation"] == 8, "session")
    web = data("text/session.json")
    need(web["s5"] and not web["warp"] and web["host"]["original"] == FIRST, "web test")
    if web["passed"]:
        need(web["host"] == {"original": FIRST, "copy": THREE, "anchor": "Clipboard anchor",
                              "cut": THREE}, "web host readback")
    else:
        need(web["reason"], "missing web limitation")
    print("Display pixels and three size sequences, Notes, separate web record:",
          "PASS" if web["passed"] else "NOT PASSED: " + ", ".join(web["reason"]))


def location():
    """Two trials on the prior build, and the same keyboard procedure after rebuilding."""
    earlier = data("text/earlier/session.json")
    web = data("text/session.json")
    notes = data("display/session.json")
    stamps = data("text/keyboard.json")
    fixed = (LAB / "docs/SYSTEM.id").read_text(encoding="ascii").strip()
    clean = (LAB / "docs/IMAGE.sha256").read_text(encoding="ascii").split()[0]
    prior = data("text/before-fix/session.json")
    need(earlier["fixed"] == prior["fixed"] != web["fixed"] == notes["fixed"] == fixed, "build mismatch")
    need(earlier["input_vdi"] == prior["input_vdi"] != web["input_vdi"] and clean == notes["clean_vdi"], "VDI")
    need(earlier["page"] == prior["page"] == web["page"] == sha(FILES / "Window.html"), "different pages")
    need(prior["s5"] and not prior["passed"] and not prior["warp"], "pre-fix session")
    need(prior["host"]["copy"] == THREE and prior["reason"] == ["cut"], "pre-fix control")
    need(prior["host"]["anchor"] == prior["host"]["cut"] == "Clipboard anchor", "unconfirmed cut")
    need(prior["observations"]["cut"] == 36 and prior["field_cleared"] is None, "pre-fix samples")
    mid = "Fold 窗沿\na20\n测试中文"
    need(len(mid.encode()) == len(THREE.encode()) == 28 and mid != THREE, "control")
    need(not earlier["passed"] and earlier["s5"] and not earlier["warp"], "first procedure")
    need(earlier["host"]["copy"] == mid and earlier["target"] == THREE, "missed line order")
    need(earlier["host"]["original"] == FIRST, "first incoming text")
    need(web["passed"] and not web["reason"] and stamps["readbacks"] == web["host_monotonic_seconds"], "rebuilt keyboard trial")
    ticks = stamps["readbacks"]
    need(ticks["original"] < ticks["copy"] < ticks["anchor"] < ticks["cut"], "host chronology")
    e = stamps["events"]
    def mark(name):
        return e[f"match {name} shot {web['shots'][name]}"]

    seq = [ticks["original"], mark("focus"), e["Ctrl+V"], mark("paste"), stamps["end_key"],
           mark("end"), e["Return a 2 0"], mark("typed"), e["Ctrl+A"], mark("selected"),
           e["Ctrl+C"], ticks["copy"], ticks["anchor"], e["Ctrl+X"], ticks["cut"], mark("cleared")]
    need(seq == sorted(seq) and len(e) == 11, "edit chronology")
    observed = [str(Decimal(str(b)) - Decimal(str(a))) for a, b in
                [(e["Ctrl+V"], mark("paste")), (e["Ctrl+C"], ticks["copy"]),
                 (e["Ctrl+X"], ticks["cut"]), (e["Ctrl+X"], mark("cleared"))]]
    need(observed == ["87.1", "4.6", "48.6", "73.4"], "observation interval")
    print("Host observation intervals, seconds (paste, copy, cut, clear):", ", ".join(observed))

    def pixels(file):
        with Image.open(DATA / "text" / (file + ".png")) as im:
            need(im.size == (1280, 800), file)
            return im.convert("RGB").crop((180, 333, 352, 423)).tobytes()
    empty = pixels("focus")
    need(empty == pixels("cut") == pixels("cleared") != pixels("paste"), "web field")
    need(pixels("earlier/copied") != pixels("selection"), "selection has not changed")
    need(pixels("selected") == pixels("selection") == pixels("copied"), "selected pixels changed")
    need((DATA / "text/round.txt").read_bytes() == (THREE + "\n" + THREE).encode(), "local disk text")
    need(pixels("local-paste") != pixels("local-cut"), "local menu control")
    print("Before fix: wrong order or no host update after Cut. Rebuild: clipboard and visible clear agree.")


def boots():
    info = data("runs.json")
    notes = data("display/session.json")
    need(info["clean_vdi"] == notes["clean_vdi"] and info["system"] == notes["fixed"], "media")
    rows = info["records"]
    need(len(set((r["set"], r["exercise"], r["phase"]) for r in rows)) == len(rows),
         "repeated disk phase")
    versions = Counter(r["guest"] for r in rows)
    present = versions.pop("0.10.0")
    need(versions == {"0.8": 2, "0.9.0-dev.1": 2, "0.9.0-dev.2": 2}, "legacy comparison set")
    found = Counter()
    for row in rows:
        need(row["prism_read_errors"] == 0 and row["entries"] >= 1 and row["generation"] >= 1,
             "unexpected disk metadata")
        if row["normal_s5_marker"] is False:
            found[(row["guest"], row["context"])] += 1
            if row["guest"] == "0.10.0":
                need((row["exercise"], row["phase"]) in {("draft", "stop"),
                                                       ("selection-startup-failure", "work")},
                     "interrupted disk")
        else:
            need(row["normal_s5_marker"] is True and "context" not in row, "S5 status")
    need(found == {("0.8", "legacy-marker-unavailable"): 2,
                   ("0.10.0", "intentional-draft-stop"): 1,
                   ("0.10.0", "initial-read-only-test-failure"): 1}, "unexpected missing S5")
    needed = {"desktop", "Window.html", "tab", "tab-button", "app", "app-button", "web-to-notes",
              "pause-seek-resume", "form", "upgrade-dev1", "upgrade-dev2", "third-party-viewer"}
    need(needed <= {r["exercise"] for r in rows if r["guest"] == "0.10.0"}, "missing cases")
    a = data("storage/selection.json")
    need(a["system"] == info["system"] and a["base"] == info["clean_vdi"], "selection base")
    need(not a["passed"] and not a["normal_s5_marker"] and a["stopped_vdi"] == a["fixture"],
         "missing negative control")
    need(a["stopped_generation"] == 1 and a["stopped_entries"] == 2 and
         a["offline_prism_read_errors"] == 0, "preserved import")
    copies = a["rechecks"]
    need(len(copies) == 9 and sum(x["exercise"] == "full" for x in copies) == 3, "replay set")
    need(sum(r["exercise"] == "startup-only" for r in rows) == 6, "short checks")
    for i, item in enumerate(copies):
        need(item["normal_s5_marker"] and item["initial_commit"] and item["generation"] >= 2,
             "recheck did not boot")
        need((item["input_vdi"] == a["fixture"]) == (i < 8) == (not item["reimported"]), "recheck input")
        need(item["drag_utf8_bytes"] == (None if i < 6 else 107), "selection bytes")
    print("First selection boot: FAILED, read only. Input/output hashes agree. Six startup and three full rechecks.")
    print("Full-disk records:", len(rows), "of which", present, "are 0.10.0; S5 markers:",
          sum(r["normal_s5_marker"] for r in rows))


def transport(decode):
    doc = data("audio/transport.json")
    samples = doc["samples"]
    need([x["name"] for x in samples] == [
        "ready", "playing", "held", "held-again", "seek", "resumed", "end"], "timeline")
    states = [s["player"] for s in samples]
    need(all(not s["error"] and s["duration"] == 16 for s in states), "media state")
    need(all(x["paused"] and not x["seeking"] for x in states[2:5]), "not still")
    _, active, held, again, step, resumed, end = [x["time"] for x in states]
    need(0 < active <= held < 12 and abs(held - again) < .05, "pause")
    need(samples[3]["guest_ms"] - samples[2]["guest_ms"] >= 2000, "short wait")
    need(abs(step - again - 2) < .25 and step < resumed < end == 16, "seek")
    n = [s["closest_gray"]["index"] for s in samples]
    need(n[2] == n[3] < n[4], "frame comparison")
    hz = doc["rate"]
    i, j = doc["longest_internal_silence"]
    need(hz == 44100 and j - i > 2 * hz and max(doc["dma_starts_reported"]) >= 2, "PCM")
    if decode:
        import numpy as np
        import soundfile as sf
        y, r = sf.read(DATA / "audio/transport.flac", always_2d=True, dtype="int16")
        nonzero = np.flatnonzero(y.any(axis=1))
        gaps = np.diff(nonzero) - 1
        k = int(np.argmax(gaps))
        need(y.shape[1] == 2 and r == hz and len(nonzero) > 5 * hz, "stereo output")
        need(int(nonzero[k]) + 1 == i and int(nonzero[k+1]) == j, "pause samples")
        need(np.count_nonzero(gaps > hz) == 1, "another long gap")
        need(i - nonzero[0] == doc["frames_before"] and nonzero[-1] + 1 - j == doc["frames_after"], "lengths")
        for side in (y[nonzero[0]:i], y[j:nonzero[-1] + 1]):
            need(len(side) > hz and np.all(side.std(axis=0) > 10), "missing signal")
    print("Player samples and pause record agree. Decoded PCM checked:", decode)


def storage():
    old = data("storage/rollback08.json")
    need(old["source_08"] == old["after_return_08"] == old["migrate_input"], "legacy input changed")
    need(old["base_010"] == data("display/session.json")["clean_vdi"] and
         old["replacement_010"] != old["after_start_010"], "migration check")
    for row, name, text in zip(old["entries"], ["one.txt", "two.txt"], [b"first", b"second"], strict=True):
        need(row["path"] == name and row["bytes"] == len(text) and
             row["sha256"] == hashlib.sha256(text).hexdigest(), "old files")
    print("0.8 migration and return: original test disk digests and both document hashes agree.")
    for source in ("dev1", "dev2"):
        patch = []
        for label in ("before", "write", "cold", "upgrade"):
            with Image.open(DATA / f"storage/{source}-{label}.png") as im:
                need(im.size == (724, 133) and im.format == "PNG", label)
                patch.append(im.convert("RGB").tobytes())
        need(len(set(patch[1:])) == 1, source + " cold/upgrade mismatch")
        need(sum(i != j for i, j in zip(*patch[:2])) > 500, source + " write")
        print(source, "write changed pixels; three readback areas match:",
              hashlib.sha256(patch[1]).hexdigest())


def sound(image):
    tracks = data("audio/captures.json")
    need(len(tracks) >= 3 and len({t["name"] for t in tracks}) == len(tracks), "tracks")
    current = (LAB / "docs/SYSTEM.id").read_text(encoding="ascii").strip()
    need(tracks[0]["stage"] == "development" and tracks[0]["system"] != current
         and not tracks[0]["passed"], "missing development control")
    for t in tracks[1:]:
        need(t["stage"] == "release" and t["system"] == current, "different build")
    need(Counter(t["route"] for t in tracks[1:]) == Counter({"desk": 2, "dual": 2}),
         "release recording set")
    if image:
        h = (LAB / "docs/IMAGE.sha256").read_text(encoding="ascii").split()[0]
        need(not image.is_symlink() and image.is_file() and sha(image) == h, "not a clean VDI")
    for t in tracks:
        filename = t["name"]
        need(re.fullmatch(r"[a-z0-9-]+\.flac", filename), "capture name")
        p = DATA / "audio" / filename
        ok = t["overlap"] > 15 * 44100 and min(t["lr"]) > 0.99
        need(sha(p) == t["sha256"] and ok == t["passed"], filename)
        print(t["stage"], filename, t["overlap"], t["lr"], "PASS" if ok else "FAIL (recorded)")
        if not image:
            continue
        import numpy as np
        import soundfile as sf
        samples, hz = sf.read(p, always_2d=True, dtype="int16")
        need(hz == 44100 and samples.shape[1] == 2, "format")
        live = np.flatnonzero(samples.any(axis=1))
        need(len(live) > 2 and int(np.max(np.diff(live))) - 1 == t["longest_zero"],
             "internal zero run: " + filename)
        need(hashlib.sha256(samples.astype("<i2", copy=False).tobytes()).hexdigest() == t["pcm"],
             "PCM checksum: " + filename)
        z = subprocess.run([sys.executable, "-B", LAB / "tools/orbit_qemu.py", image, p],
                           capture_output=True, text=True, timeout=120)
        need(("Raw PCM SHA256: " + t["pcm"]) in z.stdout, "decoded PCM differs")
        need("Normalized dot product over full overlap" in z.stdout, "missing comparison")
        need((z.returncode == 0) == ok, "verdict differs: " + filename)
        values = re.search(r"Normalized dot product over full overlap L ([-\d.]+) R ([-\d.]+)", z.stdout)
        need(values and max(abs(float(x) - v) for x, v in zip(values.groups(), t["lr"])) < 0.000005, "channel scores")
        need("capture index + %d frames" % t["lag"] in z.stdout, "offset")
        need("Overlap %d frames" % t["overlap"] in z.stdout, "overlap")
        if not ok:
            need("insufficient match" in z.stdout + z.stderr, "wrong failure")
        print("   ", next(l for l in z.stdout.splitlines() if l.startswith("Normalized")))
    if image:
        need(sha(image) == h, "image changed")
    else:
        print("Record consistency only; pass --image with the clean reference VDI to decode audio.")


def night_crossing():
    """Digests of the release HTML and the three images in its source tag."""
    expected = {
        "guides/Aster-0.11.0-QuickStart.html":
            "57e98088db1a96ea95ee50e0c8bd86feab4c20a9531cac29d54941eca1d4561d",
        "covers/night-110.webp":
            "d0c04918abe1fc037ae65b82eb5393d5ff20d3434db983106c4001b44a2bd7ce",
        "covers/looks-110.webp":
            "20a029327163198b6b865d13c73552d367d7a6015e387add6af431b324511003",
        "covers/page-110.webp":
            "5bf24b6c40474c2dcb23249157debcce8aa85b6f5646022b1882d9a80732f31a",
    }
    for name, value in expected.items():
        need(sha(ROOT / name) == value, name)
    print("0.11.0: offline QuickStart and three source images OK")


def patch_release():
    """Recheck published samples; no clipboard, API or live machine needed."""
    import csv
    folder = ROOT / "results/0.10.1"
    verify(folder, "SHA256SUMS", True)
    for suffix, digest in [
        ("Guide.pdf", "d15ed5c453bf2c6e245c3c3c086ecb95e6aaa367b10f3dda02f66b54b7a22880"),
        ("QuickStart.html", "0382856833474922e9872880211e46a9a7efa72e353536887a9be1d4b62cbf6c"),
    ]:
        need(sha(ROOT / "guides" / ("Aster-0.10.1-" + suffix)) == digest, suffix)
    with (folder / "POINTER.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    samples = {(r["case"], r["sample"]): r for r in rows}
    need(len(rows) == len(samples) == 45, "sample identity")
    need(Counter((r["version"], r["matches"], r["host_visible_pixels"]) for r in rows) == {
        ("0.10.0", "0", "0"): 4, ("0.10.1", "150", "0"): 36,
        ("0.10.1", "12", "0"): 1, ("0.10.1", "-", "94"): 4,
    }, "pointer counts")
    crop = []
    for stem, key in (("100", "control"), ("101", "enable")):
        with Image.open(folder / ("pointer-" + stem + ".png")) as pic:
            rgb = pic.convert("RGB")
        small = rgb.resize((128, 100), Image.Resampling.NEAREST)
        need(small.resize((512, 400), Image.Resampling.NEAREST).tobytes() == rgb.tobytes(), stem)
        entry = samples[(key, "4")]
        need((entry["tip_x"], entry["tip_y"]) == ("55", "139"), "tip")
        raw = small.crop((55, 43, 68, 64)).tobytes()
        need(hashlib.sha256(raw).hexdigest() == entry["rect_rgb_sha256"], key)
        crop.append(small)
    with Image.open(folder / "pointer-frame.png") as frame:
        need(frame.size == (1280, 800), "guest size")
        need(frame.convert("RGB").crop((0, 96, 128, 196)).tobytes() == crop[1].tobytes(), "crop")
    changed = [(x, y) for y in range(100) for x in range(128)
               if crop[0].getpixel((x, y)) != crop[1].getpixel((x, y))]
    need(len(changed) == 150 and all(55 <= x < 68 and 43 <= y < 64 for x, y in changed), "diff")
    need({crop[1].getpixel(p) for p in changed} == {(255,) * 3, (16,) * 3}, "arrow colors")
    text = (folder / "README.md").read_text(encoding="utf8").split("```text\n", 1)[1].split("\n```", 1)[0]
    need(len(text.encode()) == 39 and hashlib.sha256(text.encode()).hexdigest() ==
         "04f0e74975faba5b1e7584b605f25d89fa3e8a48b8e5c056150bb84ccf21b712", "practice text")
    print("0.10.1: guides, 45 observations, crop, 150 arrow pixels and 39 B exercise text OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path)
    a = parser.parse_args()
    night_crossing()
    patch_release()
    verify(LAB, "MATCH.sha256", False)
    verify(DATA, "SHA256SUMS", True)
    browser()
    displays()
    location()
    storage()
    boots()
    transport(a.image is not None)
    sound(a.image)
    print("Sample checks complete. This did not launch a VM or certify a host.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, ImportError, KeyError, IndexError, subprocess.SubprocessError) as exc:
        sys.exit("Stopped: " + str(exc))
