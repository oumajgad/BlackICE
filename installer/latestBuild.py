"""Whether the release "latest" of the mod has to be built again, and of which commit.

Run by the Latest installer action (.github/workflows/build-latest.yml) after
every push to master and once an hour. It

  1. waits while OpenHOI3's own pipeline is building its main branch, so that a
     change made to both is never shipped on the engine from before it,
  2. reads what the release "latest" of the mod was built of, from the line
     releaseNotes.py writes into its notes,
  3. sets that beside the mod's newest commit and the engine's newest build.

It is to be built where the engine is another one, or where something changed
that the installer ships - a change to the documents alone builds nothing.

    python installer/latestBuild.py --no-wait      what it would say now

In an action it writes 'build' (true or false) and 'commit' to $GITHUB_OUTPUT.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import releaseCommon  # noqa: E402  - needs REPO on the path first

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "oumajgad/BlackICE")
BRANCH = "master"
WORKFLOW = "build-latest.yml"

ENGINE = releaseCommon.ENGINE_REPOSITORY.split("github.com/")[1]
ENGINE_WORKFLOW = "build.yml"
ENGINE_BRANCH = "main"

# What an installer is made of. A change to anything else makes no new one.
SHIPPED = tuple(folder + "/" for folder in releaseCommon.MOD_FOLDERS) + (
    "installer/", "Mod File/", "releaseCommon.py", "tools/visualizeStatistics/",
    ".github/workflows/build-installer.yml")

# GitHub lists no more files than this when two commits are compared.
COMPARE_LIMIT = 300

# How long after a push the engine's own push is given to arrive, and how long
# an engine's build is waited for. One takes about eight minutes.
GRACE_SECONDS = 60
WAIT_MINUTES = 40


def get(path):
    """The answer of GitHub's API to \\p path, or None where there is no such thing."""
    request = urllib.request.Request(API + "/" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "BlackICE-installer-build"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def waitForEngine():
    """Return once no build of the engine's main branch is queued or running."""
    deadline = time.monotonic() + WAIT_MINUTES * 60
    while True:
        runs = get("repos/%s/actions/workflows/%s/runs?branch=%s&event=push&per_page=10"
                   % (ENGINE, ENGINE_WORKFLOW, ENGINE_BRANCH))
        running = [run for run in (runs or {}).get("workflow_runs", []) if run["status"] != "completed"]
        if not running:
            print("No build of the engine is under way.")
            return
        if time.monotonic() > deadline:
            print("::warning::The engine is still building after %d minutes; going on with its last build. "
                  "The hourly check takes the new one." % WAIT_MINUTES)
            return
        print("Waiting for the engine's build of %s ..." % running[0]["head_sha"][:7], flush=True)
        time.sleep(30)


def engineRelease():
    """(version, when it was published) of the engine's newest build.

    The version is read from the release's title, which its pipeline changes
    last, when all of the release's files are in place.
    """
    release = get("repos/%s/releases/tags/%s" % (ENGINE, releaseCommon.ENGINE_LATEST_TAG))
    if release is None:
        raise SystemExit("%s has no release '%s'." % (ENGINE, releaseCommon.ENGINE_LATEST_TAG))
    version = re.search(r"\((openhoi3-[^)\s]+)\)", release["name"] or "")
    if not version:
        raise SystemExit("The title of the engine's release names no version: %r" % release["name"])
    return version.group(1), max(asset["updated_at"] for asset in release["assets"])


def shippedChanges(files):
    """Those of the files of a comparison that an installer is made of."""
    changed = []
    for entry in files:
        # A file moved out of the mod is a change of it too.
        names = [entry["filename"], entry.get("previous_filename") or ""]
        if any(name.startswith(SHIPPED) for name in names):
            changed.append(entry["filename"])
    return changed


def reasonToBuild(head, engine):
    """Why the release has to be built again, or None where it is up to date."""
    release = get("repos/%s/releases/tags/%s" % (REPOSITORY, releaseCommon.LATEST_VERSION))
    if release is None:
        return "there is no release '%s' yet" % releaseCommon.LATEST_VERSION
    built = releaseCommon.readBuiltLine(release["body"] or "")
    if built is None:
        return "the release's notes do not say what it was built of"
    commit, builtEngine = built
    if not release["assets"]:
        return "the release has no installer"
    if builtEngine != engine:
        return "the engine is %s, and the release has %s" % (engine, builtEngine)
    if commit == head:
        return None
    comparison = get("repos/%s/compare/%s...%s" % (REPOSITORY, commit, head))
    if comparison is None:
        return "%s, which the release was built of, is not in the repository any more" % commit[:7]
    files = comparison.get("files", [])
    if len(files) >= COMPARE_LIMIT:
        return "%d files or more changed since %s" % (COMPARE_LIMIT, commit[:7])
    changed = shippedChanges(files)
    if changed:
        return "%d files of the mod changed since %s, %s among them" % (len(changed), commit[:7], changed[0])
    return None


def failedAlready(head, enginePublished):
    """Whether this commit was tried on this engine before and failed.

    Asked by the hourly check alone: without it a mod the validator refuses would
    fail again every hour until somebody mends it.
    """
    runs = get("repos/%s/actions/workflows/%s/runs?status=failure&head_sha=%s&per_page=20"
               % (REPOSITORY, WORKFLOW, head))
    return any(run["created_at"] > enginePublished for run in (runs or {}).get("workflow_runs", []))


def main():
    parser = argparse.ArgumentParser(description="Whether the release 'latest' has to be built again.")
    parser.add_argument("--no-wait", action="store_true", help="do not wait for a build of the engine")
    parser.add_argument("--force", action="store_true", help="build whatever the release holds")
    arguments = parser.parse_args()
    event = os.environ.get("GITHUB_EVENT_NAME", "")

    if not arguments.no_wait:
        if event == "push":
            time.sleep(GRACE_SECONDS)
        waitForEngine()

    # The branch as it is now, not as it was when the run was started: after a wait it may have moved on.
    head = get("repos/%s/commits/%s" % (REPOSITORY, BRANCH))["sha"]
    engine, published = engineRelease()
    print("The mod:    %s\nThe engine: %s, published %s" % (head, engine, published))

    reason = "it was asked for" if arguments.force else reasonToBuild(head, engine)
    if reason and event == "schedule" and failedAlready(head, published):
        print("::notice::Not built: this commit already failed on this engine. A push, a new engine or a run "
              "by hand tries again.")
        reason = None

    print("To be built: " + reason if reason else "Nothing to build.")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write("build=%s\ncommit=%s\n" % ("true" if reason else "false", head))
    return 0


if __name__ == "__main__":
    sys.exit(main())
