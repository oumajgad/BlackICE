"""The notes of a release of the mod on GitHub, and the check that a version is ready for one.

    python installer/releaseNotes.py 16.0 --check
    python installer/releaseNotes.py 16.0 --installer "installer/output/BlackICE 16.0 Setup.exe" --out notes.md
    python installer/releaseNotes.py latest --commit <sha> --installer "installer/output/BlackICE latest Setup.exe"

A release is published by the Build installer action when a tag v<version> is
pushed (.github/workflows/build-installer.yml): the tag v16.0 builds
"BlackICE 16.0 Setup.exe" and publishes it as the release "BlackICE 16.0". This
file writes what that release's page says: how to install, the Highlights of the
version's changelog with a link to the whole of it, which OpenHOI3 engine is
shipped and where its source is - the engine is GPL-3.0, and that link is what
shipping it asks of us - and the installer's SHA-256.

--check is run before the long build, so that a tag pushed too early fails in
seconds: a release wants docs/changelog/<version>.md, with the day of the
release in its heading. A version with anything after its number - 16.1rc1 -
is a test build, published as a pre-release: nothing is asked of the
changelog, and its notes take the Highlights of the version's own file where
there is one and of dev.md where there is not.

The version "latest" is the rolling build (.github/workflows/build-latest.yml).
Its notes name the commit built and the engine unpacked in installer/openhoi,
which is the one shipped, and carry the whole of what dev.md has so far.
"""
import argparse
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import releaseCommon  # noqa: E402  - needs REPO on the path first
import fetchEngine  # noqa: E402  - beside this file

CHANGELOG = os.path.join(REPO, "docs", "changelog")
DEV_FILE = "dev.md"

# Where this repository is, for the link to the changelog. The action says it;
# a run by hand takes the mod's own.
_SERVER = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
_REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "oumajgad/BlackICE")

_NUMBER = re.compile(r"\d+(\.\d+)*")


def isRelease(version):
    """Whether \\p version is a version's number and nothing else: 16.0, not 16.1rc1 or GitHub."""
    return _NUMBER.fullmatch(version) is not None


def changelogFile(version):
    """The changelog file a build of \\p version is described by, or None.

    A release's is its own. A test build's is the file of the number it begins
    with where that is written already, and the one in development otherwise.
    """
    if isRelease(version):
        names = [version + ".md"]
    else:
        number = _NUMBER.match(version)
        names = ([number.group(0) + ".md"] if number else []) + [DEV_FILE]
    for name in names:
        if os.path.isfile(os.path.join(CHANGELOG, name)):
            return name
    return None


def _read(name):
    with open(os.path.join(CHANGELOG, name), encoding="utf-8") as handle:
        return handle.read()


def check(version):
    """What stands in the way of releasing \\p version, as lines; none when it is ready."""
    if not isRelease(version):
        return []
    name = version + ".md"
    if not os.path.isfile(os.path.join(CHANGELOG, name)):
        return ["docs/changelog/%s is not there. A release wants its changelog: rename dev.md to it "
                "(docs/changelog/README.md, Releasing a version)." % name]
    heading = re.search(r"^## \[%s\] - (.*)$" % re.escape(version), _read(name), re.MULTILINE)
    if not heading:
        return ["docs/changelog/%s has no heading '## [%s] - <day>'." % (name, version)]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", heading.group(1).strip()):
        return ["docs/changelog/%s says '%s' where the day of the release belongs, as YYYY-MM-DD."
                % (name, heading.group(1).strip())]
    return []


def highlights(text):
    """The lines under '### Highlights', up to the next heading of its level or above."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.strip().lower() == "### highlights":
            break
    else:
        return ""
    taken = []
    for line in lines[index + 1:]:
        if re.match(r"#{1,3} ", line):
            break
        taken.append(line.rstrip())
    return "\n".join(taken).strip("\n")


def unreleased(text):
    """What dev.md holds under its heading '## [dev] - Unreleased'."""
    parts = re.split(r"^## \[dev\].*$", text, maxsplit=1, flags=re.MULTILINE)
    return parts[1].strip() if len(parts) == 2 else ""


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def notes(version, installer=None, tag=None):
    """The release's notes, as markdown."""
    tag = tag or ("v" + version)
    out = []
    if isRelease(version):
        out.append("BlackICE %s, for Hearts of Iron 3: Their Finest Hour, played on OpenHOI3." % version)
    else:
        out.append("**A test build of BlackICE, version %s - not a release.**" % version)
    out.append("")
    out.append("**To install**: download the `Setup.exe` below, run it, and point it at your Hearts of Iron 3 "
               "folder - the one with `hoi3_tfh.exe` in it. It needs a 64 bit Windows 10 or later. Saved games of "
               "other versions are not touched.")

    name = changelogFile(version)
    if name:
        text = highlights(_read(name))
        if text:
            out += ["", "## Highlights", "", text]
        out += ["", "The whole changelog: [docs/changelog/%s](%s/%s/blob/%s/docs/changelog/%s)"
                % (name, _SERVER, _REPOSITORY, tag, name)]

    engineSource = "%s/tree/%s" % (releaseCommon.ENGINE_REPOSITORY, releaseCommon.engineTag())
    out += ["", "## The engine", "",
            "BlackICE is played on [OpenHOI3](%s), which the installer brings along, and no longer on the original "
            "game, whose files it leaves as they are. The engine shipped is `%s`. "
            "OpenHOI3 is under the GNU General Public License, version 3; the "
            "source of the engine shipped is %s"
            % (releaseCommon.ENGINE_REPOSITORY, releaseCommon.ENGINE_VERSION, engineSource)]

    if installer:
        out += ["", "SHA-256 of `%s`:" % os.path.basename(installer), "", "    " + _sha256(installer)]
    return "\n".join(out) + "\n"


def latestNotes(commit, engine, installer=None):
    """The notes of the release "latest": the build of \\p commit on \\p engine."""
    site = "%s/%s" % (_SERVER, _REPOSITORY)
    # A build between two releases is 'openhoi3-<date>-<commit>', a release 'openhoi3-<x>'.
    build = re.fullmatch(r"openhoi3-[\d.]+-([0-9a-f]+)", engine)
    source = build.group(1) if build else "v" + engine[len("openhoi3-"):]
    out = ["**The newest state of BlackICE, made again at every change to the mod or to OpenHOI3 - not a release.**",
           "It is for trying what is not released yet, and can be broken. To play a campaign take the "
           "[newest release](%s/releases/latest)." % site,
           "",
           "- The mod: [`%s`](%s/tree/%s)" % (commit[:7], site, commit),
           "- The engine: [`%s`](%s/tree/%s)" % (engine, releaseCommon.ENGINE_REPOSITORY, source),
           "",
           "**To install**: download the `Setup.exe` below, run it, and point it at your Hearts of Iron 3 folder - "
           "the one with `hoi3_tfh.exe` in it. It needs a 64 bit Windows 10 or later. It is installed as "
           "`BlackICE latest`, beside the version you play and with saves of its own. A newer build is installed "
           "over it: that replaces the mod's files, with any changes you made to them, and keeps the saves. A save "
           "may not carry over from one build to the next.",
           "",
           "The tag `latest` only names this page's address and is not moved with each build: the commit built is "
           "the one named here."]
    text = unreleased(_read(DEV_FILE)) if os.path.isfile(os.path.join(CHANGELOG, DEV_FILE)) else ""
    if text:
        out += ["", "## Not released yet", "", text]
    out += ["", "## The engine", "",
            "[OpenHOI3](%s) is under the GNU General Public License, version 3; the source of the engine shipped is "
            "%s/tree/%s" % (releaseCommon.ENGINE_REPOSITORY, releaseCommon.ENGINE_REPOSITORY, source)]
    if installer:
        out += ["", "SHA-256 of `%s`:" % os.path.basename(installer), "", "    " + _sha256(installer)]
    out += ["", releaseCommon.builtLine(commit, engine)]
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description="The notes of a release of the mod, and the check before one.")
    parser.add_argument("version", help="e.g. 16.0 - the tag without its v")
    parser.add_argument("--check", action="store_true",
                        help="only say whether the changelog is ready for a release of this version")
    parser.add_argument("--installer", help="the built Setup.exe, for its SHA-256")
    parser.add_argument("--tag", help="the tag the release is of; v<version> where not given")
    parser.add_argument("--commit", help="for the version 'latest': the commit built")
    parser.add_argument("--out", help="write the notes here instead of printing them")
    arguments = parser.parse_args()

    problems = check(arguments.version)
    if problems:
        for problem in problems:
            print("NOT READY: " + problem)
        return 1
    if arguments.check:
        kind = "a release" if isRelease(arguments.version) else "a test build, published as a pre-release"
        print("%s: %s. Changelog: %s" % (arguments.version, kind, changelogFile(arguments.version) or "none"))
        return 0

    if arguments.installer and not os.path.isfile(arguments.installer):
        print("NOT THERE: " + arguments.installer)
        return 1
    if arguments.version == releaseCommon.LATEST_VERSION:
        engine = fetchEngine.fetchedVersion()
        if not engine or not re.fullmatch(r"[0-9a-f]{40}", arguments.commit or ""):
            print("NOT READY: '%s' wants --commit with the whole hash, and an engine in installer/openhoi."
                  % arguments.version)
            return 1
        text = latestNotes(arguments.commit, engine, arguments.installer)
    else:
        text = notes(arguments.version, arguments.installer, arguments.tag)
    if arguments.out:
        with open(arguments.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        print("Wrote " + arguments.out)
    else:
        sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
