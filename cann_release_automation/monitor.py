#!/usr/bin/env python3
"""Detect CANN versions announced on the community bulletins that we miss.

Run from the repository root:

    python3 cann_release_automation/monitor.py --check

Prints a JSON report with ``new_versions`` (uncovered, buildable stable/beta
versions), ``announced_not_buildable`` (announced, but OBS lacks part of the
package set), and ``covered_versions`` (versions in the merged bulletin/download
map that the repository already covers).

A version is reported only when it is uncovered, fresh (it sorts above the
newest covered version, or was published after the newest covered publish
time) and buildable (full OBS package set on both arches).

Adapted from Ascend/cann-container-image pull request #131 by wjunLu.
"""
import argparse
import json
import re
import sys

import requests

from common.availability import (AvailabilityUnknown, cann_url_prefix, check_files,
                          obs_base_url, probe_settings, required_files, scan_beta,
                          version_sort_key, TEMPLATE_PY)
from common.matrix import MatrixError, load_matrix_chips
from common.profiles import classify_version as match_kind, load_profiles
from common.registry import is_known, known_tokens

BULLETIN_LIST_URL = ("https://www.hiascend.com/ascendgateway/ascendservice/"
                     "bulletins/front/list")
BULLETIN_REFERER = "https://www.hiascend.com/productbulletins?tab=CANN"
DOWNLOAD_INFO_URL = ("https://www.hiascend.com/ascendgateway/ascendservice/"
                     "cann/info/zh/0")
DOWNLOAD_REFERER = ("https://www.hiascend.com/developer/download/community/"
                    "result?module=cann")
PROFILES_JSON = "cann_release_automation/config/release_profiles.json"

_VERSION_PREFIX_RE = re.compile(r"^\s*CANN\s*", re.I)
_OBS_DIR_RE = re.compile(r"/CANN(?:%20| )([^/]+)/")
_OBS_T_DIR_RE = re.compile(r"^\d+\.\d+\.T\d+$")


def normalize_version_name(name):
    """Strip the product prefix some bulletin entries carry.

    The feed occasionally contains "CANN 9.3.0-beta.1" instead of
    "9.3.0-beta.1"; the prefix breaks coverage matching and the OBS scan.
    """
    return _VERSION_PREFIX_RE.sub("", name).strip()


class BulletinAPIError(RuntimeError):
    """The bulletin gateway answered unexpectedly."""


def make_session():
    """Session carrying the Referer the bulletin gateway requires."""
    session = requests.Session()
    session.headers["Referer"] = BULLETIN_REFERER
    return session


def fetch_bulletin_versions(session):
    """Fetch all CANN community bulletins as {versionName: {id, publishTime}}."""
    versions = {}
    page = 1
    while True:
        # The gateway ignores pageNum and honors pageSize, so ask for a
        # full page; the stop conditions below still guard the loop.
        resp = session.get(BULLETIN_LIST_URL, params={
            "productName": "CANN", "bulletinsType": 0, "versionType": 0,
            "lang": "zh", "pageNum": page, "pageSize": 200,
        }, timeout=30)
        if resp.status_code != 200:
            raise BulletinAPIError(
                f"bulletin list returned HTTP {resp.status_code}: {resp.text[:200]}")
        payload = resp.json()
        try:
            data = payload["data"]["list"]
            total = payload["data"]["totalCount"]
        except (KeyError, TypeError) as exc:
            raise BulletinAPIError(
                f"unexpected bulletin payload: {exc}: {str(payload)[:300]}")
        before = len(versions)
        for item in data:
            versions[normalize_version_name(item["versionName"])] = {
                "id": item["id"], "publishTime": item["publishTime"]}
        if not data or len(versions) >= total or len(versions) == before:
            return versions
        page += 1


def extract_obs_dir(package_list):
    """Official OBS directory (CANN x.y.Tn) from the page's download URLs."""
    dirs = set()
    for package in package_list or []:
        if not isinstance(package, dict):
            continue
        url = package.get("downloadUrl")
        if not isinstance(url, str):
            continue
        match = _OBS_DIR_RE.search(url)
        if match:
            dirs.add(match.group(1))
    t_dirs = sorted(d for d in dirs if _OBS_T_DIR_RE.match(d))
    if len(t_dirs) == 1:
        return t_dirs[0]
    if len(t_dirs) > 1:
        print(f"[cann-release] WARN: multiple OBS directories on the download "
              f"page: {t_dirs}", file=sys.stderr)
    return ""


def fetch_download_page_latest(session):
    """Latest release from the download page, or None when it is unavailable.

    The page reports the official OBS directory for preview builds, which the
    bulletin does not. It is best-effort: a failure must never block the run.
    """
    try:
        resp = session.get(DOWNLOAD_INFO_URL,
                           headers={"Referer": DOWNLOAD_REFERER}, timeout=30)
        if resp.status_code != 200:
            raise ValueError(f"HTTP {resp.status_code}")
        data = resp.json()["data"]
        version = normalize_version_name(data["versionName"])
        if not version:
            raise ValueError("empty version name")
        return {
            "version": version,
            "publishTime": data.get("publishTime") or "",
            "oss_dir": extract_obs_dir(data.get("packageList")),
        }
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        print(f"[cann-release] WARN: download page source unavailable: {exc}",
              file=sys.stderr)
        return None


def merge_download_page(bulletins, page):
    """Add the page's latest release to the bulletin map; return OBS hints."""
    if not page:
        return {}
    version = page["version"]
    if version not in bulletins:
        bulletins[version] = {"id": None,
                              "publishTime": page["publishTime"]}
    return {version: page["oss_dir"]} if page["oss_dir"] else {}


def publish_floor(bulletins, tokens):
    """Newest publishTime among bulletin versions the repository covers."""
    times = [bulletins[v].get("publishTime") or "" for v in bulletins
             if is_known(v, tokens)]
    return max(times) if times else None


def newest_covered(bulletins, tokens):
    """Highest covered bulletin version by version order (not by date)."""
    covered = [v for v in bulletins if is_known(v, tokens)]
    return max(covered, key=version_sort_key) if covered else None


def candidate_versions(bulletins, tokens):
    """Uncovered stable/beta versions that are genuinely new to this repo.

    Both guards are OR-ed: the version sorts above the newest covered one, or
    its bulletin was published after the newest covered publish time. The
    first catches betas announced ahead of the stable they precede; the
    second catches a lower-numbered release published later. Skipped history
    stays quiet under both.
    """
    if not tokens:
        # known_tokens() tolerates missing registry files; an empty set means
        # history cannot be told apart from news, so refuse instead of
        # reporting every uncovered bulletin version.
        raise BulletinAPIError(
            "the repository registry returned no known versions; refusing "
            "to judge freshness")
    floor = publish_floor(bulletins, tokens)
    newest = newest_covered(bulletins, tokens)
    if newest is None:
        # No covered version in the payload means freshness cannot be judged;
        # "report everything" would resurface skipped history, so refuse.
        raise BulletinAPIError(
            "the bulletin list contains none of the versions this repository "
            "covers; the API payload looks incomplete, refusing to judge "
            "freshness")
    candidates = []
    for version in bulletins:
        if is_known(version, tokens):
            continue
        above_newest = (newest is None or
                        version_sort_key(version) > version_sort_key(newest))
        published_after_floor = (floor is not None and
                                 (bulletins[version].get("publishTime") or "") > floor)
        if above_newest or published_after_floor:
            candidates.append(version)
    return sorted(candidates, key=version_sort_key)


def buildability(version, kind, policy, base_url, chips, oss_dir_hint=""):
    """Decide whether this version's full package set exists on OBS.

    Returns (buildable, oss_dir, reason, missing_sample). A beta with a
    directory hint from the download page is probed directly; otherwise the
    OBS directory is discovered by scanning. Raises AvailabilityUnknown when
    a probe could not be decided.
    """
    files = required_files(policy, version, chips)
    missing_statuses = policy["missing_statuses"]
    if kind == "beta":
        if oss_dir_hint:
            prefix = cann_url_prefix(base_url, version, kind, oss_dir_hint)
            missing, unknown = check_files(prefix, files, missing_statuses,
                                           probe_settings(policy))
            if unknown:
                raise AvailabilityUnknown(
                    f"probing {prefix} answered unclearly: {unknown[:3]}")
            if missing:
                return (False, "",
                        f"package set incomplete under {oss_dir_hint} "
                        f"({len(missing)}/{len(files)} files missing)",
                        missing[:4])
            return True, oss_dir_hint, "", []
        buildable_dir, found, incomplete = scan_beta(
            base_url, version, files, policy, missing_statuses)
        if buildable_dir:
            return True, buildable_dir, "", []
        if incomplete:
            directory = sorted(incomplete)[0]
            sample = incomplete[directory]
            return (False, "",
                    f"package set incomplete under {directory} "
                    f"({len(sample)}/{len(files)} files missing)", sample[:4])
        return False, "", "no OBS directory found for this beta", []

    prefix = cann_url_prefix(base_url, version, kind)
    missing, unknown = check_files(prefix, files, missing_statuses,
                                   probe_settings(policy))
    if unknown:
        raise AvailabilityUnknown(
            f"probing {prefix} answered unclearly: {unknown[:3]}")
    if missing:
        return (False, "",
                f"package set incomplete ({len(missing)}/{len(files)} files "
                "missing)", missing[:4])
    return True, version, "", []


def cmd_check(session):
    bulletins = fetch_bulletin_versions(session)
    if not bulletins:
        # An empty universe means the API shape changed; reporting "nothing
        # new" on it would wrongly close open notifications.
        raise BulletinAPIError("bulletin list came back empty")
    tokens = known_tokens()
    oss_hints = merge_download_page(bulletins, fetch_download_page_latest(session))
    candidates = candidate_versions(bulletins, tokens)
    covered_versions = sorted(
        (v for v in bulletins if is_known(v, tokens)),
        key=version_sort_key)
    try:
        profiles = load_profiles(PROFILES_JSON)
    except (OSError, ValueError) as exc:
        raise BulletinAPIError(f"cannot load {PROFILES_JSON}: {exc}") from exc
    kinds = profiles.get("kinds", [])
    try:
        policy = profiles["availability"]
    except KeyError as exc:
        raise BulletinAPIError(
            f"{PROFILES_JSON} has no 'availability' section") from exc
    try:
        chips = load_matrix_chips()
    except MatrixError as exc:
        raise BulletinAPIError(f"invalid release matrix: {exc}") from exc
    base_url = obs_base_url(TEMPLATE_PY)
    print(f"[cann-release] probing packages for {len(candidates)} candidate(s); "
          f"matrix chips: {chips}", file=sys.stderr)

    new_versions, not_buildable = [], []
    for version in candidates:
        kind = match_kind(version, kinds)
        if kind is None:
            print(f"[cann-release] skipping {version}: no matching naming kind",
                  file=sys.stderr)
            continue
        publish_time = bulletins[version].get("publishTime") or ""
        buildable, oss_dir, reason, missing = buildability(
            version, kind, policy, base_url, chips,
            oss_hints.get(version, ""))
        if buildable:
            new_versions.append({"version": version,
                                 "publishTime": publish_time,
                                 "oss_dir": oss_dir if kind == "beta" else ""})
        else:
            not_buildable.append({"version": version,
                                  "publishTime": publish_time,
                                  "reason": reason, "missing": missing})
            print(f"[cann-release] announced but not buildable: {version} - {reason}",
                  file=sys.stderr)

    print(json.dumps({"new_versions": new_versions,
                      "announced_not_buildable": not_buildable,
                      "covered_versions": covered_versions},
                     indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="CANN new-release monitor")
    parser.add_argument("--check", action="store_true",
                        help="report new bulletin versions as JSON")
    args = parser.parse_args()
    if not args.check:
        parser.error("pass --check")
    cmd_check(make_session())


if __name__ == "__main__":
    main()
