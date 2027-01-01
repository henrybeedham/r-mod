#!/usr/bin/env python3
"""Says in plain words what a mod file is, before it goes into a camera. Reads files only, and writes nothing.

    python3 tools/check_build.py build/my-r5-xpan        a build folder
    python3 tools/check_build.py /Volumes/EOS_DIGITAL    a card with autoexec.bin on it
    python3 tools/check_build.py autoexec.bin            a file

A file that is not in a build folder is looked up by its SHA-256 in the builds on this computer (build/, or --builds DIR).
Exit code 0: nothing wrong was found. 1: do not use the file. 2: whole, but nobody here knows what is in it."""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import re
import sys

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

import features  # noqa: E402
from gui import runner  # noqa: E402
import image_format  # noqa: E402

MAX_BYTES = 0x200000  # handoff.ld refuses a longer image
NAME = "autoexec.bin"
GOOD, BAD, UNKNOWN = 0, 1, 2
SUMMARY_ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError)


@dataclass
class Report:
    image: Path | None = None
    good: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    summary: runner.BuildSummary | None = None

    @property
    def code(self) -> int:
        return BAD if self.problems else GOOD if self.summary else UNKNOWN


def find_image(path: Path) -> Path | None:
    """The file itself, or autoexec.bin in a folder, in capitals or not (a camera card has it in capitals)."""
    if path.is_file():
        return path
    if path.is_dir():
        return next((p for p in sorted(path.iterdir()) if p.name.lower() == NAME and p.is_file()), None)
    return None


def find_build(sha256: str, image: Path, builds: Path) -> tuple[runner.BuildSummary | None, str | None]:
    """The build record that belongs to these bytes, and a problem when the record beside the file is for other bytes."""
    beside = image.parent / "build.json"
    if beside.is_file():
        try:
            summary = runner.summarize(image.parent)
        except SUMMARY_ERRORS:
            return None, "build.json beside the file can't be read."
        if summary.sha256 == sha256 and summary.sha256_matches_build_json:
            return summary, None
        return None, "The file is not the one that build.json describes. It was changed or swapped after the build."
    for record in sorted(builds.glob("*/build.json")) if builds.is_dir() else ():
        try:
            summary = runner.summarize(record.parent)
        except SUMMARY_ERRORS:
            continue
        if summary.sha256 == sha256 and summary.sha256_matches_build_json:
            return summary, None
    return None, None


def check(path: Path, builds: Path) -> Report:
    report = Report(image=find_image(path))
    if report.image is None:
        report.problems.append(f"There is no {NAME} in {path}.")
        return report
    size = report.image.stat().st_size
    if size > MAX_BYTES:
        report.problems.append(f"The file is too large for a mod ({size:,} bytes).")
        return report
    data = report.image.read_bytes()
    try:
        image_format.inspect_image(data)
    except image_format.FormatError as exc:
        report.problems.append(f"The file is damaged or is not a mod: {exc} The camera would stop on a dark screen.")
        return report
    report.good.append(f"The file is whole ({size:,} bytes, checksum right).")
    sha256 = hashlib.sha256(data).hexdigest()
    report.summary, problem = find_build(sha256, report.image, builds)
    if problem:
        report.problems.append(problem)
    texts = re.findall(rb"ROM_SHA256=([0-9a-f]{64})\nSOURCE_SHA256=([0-9a-f]{64})\n", data)
    if len(texts) != 1:
        report.problems.append("The file holds no R Mod build text, so it is another program or a very old build.")
    elif report.summary:
        rom, source = (t.decode() for t in texts[0])
        if source != report.summary.source_manifest_sha256 or rom != (report.summary.rom_sha256 or "0" * 64):
            report.problems.append("The build text inside the file belongs to another build than its build.json.")
    if report.summary:
        report.good.append(f"It is the build in {report.summary.output_dir}.")
        if report.summary.heap_margin < 0:
            report.problems.append("The build leaves Canon's software less memory than the safety floor.")
        if report.summary.options.get("screenshot", "off") != "off":
            on_card = report.image.parent / "DCIM"
            if on_card.is_dir() and not (on_card / "R5SHOTS").is_dir():
                report.notes.append("Screenshots need the folder DCIM/R5SHOTS on the card. It is missing, and the camera does not make it.")
    return report


def text_of(report: Report, manifest: features.FeatureManifest) -> str:
    lines = [f"Checked: {report.image}"] if report.image else []
    lines += [f"  OK       {t}" for t in report.good] + [f"  PROBLEM  {t}" for t in report.problems]
    lines += [f"  NOTE     {t}" for t in report.notes]
    s = report.summary
    if s:
        profile = manifest.profiles[s.profile]
        lines += ["", "What is in it:", f"  {profile.label} [{manifest.status_levels[profile.status].label}]"]
        off = []
        for oid, value in s.options.items():
            option = manifest.options[oid]
            choice = option.choice(value)
            if value == option.default:
                off.append(option.label)
            else:
                level = f" [{manifest.status_levels[choice.status].label}]" if choice.status else ""
                lines.append(f"  {option.label}: {choice.label}{level}")
        if off:
            lines.append("Not in it: " + ", ".join(off))
        lines += ["", f"Only for the {manifest.target}.",
                  "Made with a firmware copy." if s.rom_sha256 else
                  "Made without a firmware copy: the camera checks its own firmware at each start.",
                  f"SHA-256 {s.sha256}", "",
                  "The words in brackets are about the feature in some build, not about this file. Only a try on your camera",
                  "shows that this file works there."]
    lines += ["", {GOOD: "Nothing wrong was found in the file.", BAD: "DO NOT USE this file.",
                   UNKNOWN: "The file is whole, but no build on this computer matches it, so what is in it is unknown."}[report.code]]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", type=Path, help="a build folder, a card, or a file")
    ap.add_argument("--builds", type=Path, default=TOOLS_DIR.parent / "build", help="where to look for builds (default: build/)")
    args = ap.parse_args(argv)
    try:
        report = check(args.path, args.builds)
    except OSError as exc:
        print(f"The file can't be read: {exc}", file=sys.stderr)
        return BAD
    print(text_of(report, features.load()))
    return report.code


if __name__ == "__main__":
    raise SystemExit(main())
