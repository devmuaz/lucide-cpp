"""Extract release notes or publish verified source assets from the release job."""

import argparse
import hashlib
import os
import re
import subprocess
from pathlib import Path

NUMBER = r"(?:0|[1-9][0-9]*)"
IDENTIFIER = rf"(?:{NUMBER}|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
TAG = re.compile(rf"v{NUMBER}\.{NUMBER}\.{NUMBER}(?:-{IDENTIFIER}(?:\.{IDENTIFIER})*)?")


def validate_tag(tag):
    if not TAG.fullmatch(tag):
        raise ValueError(
            f"Invalid release tag {tag!r}. Expected vMAJOR.MINOR.PATCH or e.g. v0.2.0-beta.1"
        )


def release_notes(changelog, tag):
    validate_tag(tag)
    pending = ""
    for entry in re.split(r"^##[ \t]+", changelog, flags=re.MULTILINE)[1:]:
        heading, _, body = entry.partition("\n")
        if heading.startswith((f"[{tag}]", f"[{tag[1:]}]")) and body.strip():
            return body.strip()
        if heading.strip() in ("[Unreleased]", "Unreleased"):
            pending = body.strip()
    if not pending:
        raise ValueError(f"No release notes for {tag} or Unreleased in CHANGELOG.md")
    return pending


def checksum(archive):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    return f"{digest}  {archive.name}\n"


def publish(assets, repo, tag, commit):
    validate_tag(tag)
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Missing or invalid tested commit")
    archive = assets / f"lucide-cpp-{tag}.tar.gz"
    manifest = assets / f"{archive.name}.sha256"
    notes = assets / "notes.md"
    if not notes.read_text(
        encoding="utf-8"
    ).strip() or manifest.read_text() != checksum(archive):
        raise ValueError("Missing release notes or incorrect archive checksum")

    # Include drafts. Any API error fails closed, including a deleted tag.
    releases = subprocess.check_output(
        ["gh", "api", "--paginate", f"repos/{repo}/releases", "--jq", ".[].tag_name"],
        text=True,
    )
    if tag in releases.splitlines():
        raise ValueError(f"A release already exists for {tag}")
    current = subprocess.check_output(
        ["gh", "api", f"repos/{repo}/commits/tags/{tag}", "--jq", ".sha"], text=True
    ).strip()
    if current != commit:
        raise ValueError("Release tag no longer points to the tested commit")

    command = [
        "gh",
        "release",
        "create",
        tag,
        str(archive),
        str(manifest),
        "--repo",
        repo,
        "--verify-tag",
        "--title",
        f"Lucide C++ {tag}",
        "--notes-file",
        str(notes),
    ]
    if "-" in tag:
        command.extend(["--prerelease", "--latest=false"])
    subprocess.run(command, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["notes", "publish"])
    args = parser.parse_args()
    try:
        tag = os.environ["GITHUB_REF_NAME"]
        if args.command == "notes":
            print(release_notes(Path("CHANGELOG.md").read_text(encoding="utf-8"), tag))
            if os.environ.get("GITHUB_OUTPUT"):
                with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
                    print(
                        "publisher="
                        + hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                        file=output,
                    )
        else:
            publish(
                Path(__file__).parent,
                os.environ["GITHUB_REPOSITORY"],
                tag,
                os.environ["TESTED_COMMIT"],
            )
    except ValueError as error:
        parser.error(str(error))
