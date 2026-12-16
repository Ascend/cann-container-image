# CANN release monitor

[English](cann_release_monitor.md) | [简体中文](cann_release_monitor_zh.md)

`cann_release_automation/monitor.py` checks the CANN bulletins and download page
every day, finds releases the repository has not covered yet, and verifies the
OBS package set. The result is a JSON report; GitHub Actions uses it to open
issues, and a maintainer comments `/release-cann` to start the image release
process.

## Usage

### Automated runs

`.github/workflows/check_cann_release.yml` runs at 01:23 UTC every day and can
also be dispatched manually with `workflow_dispatch`.

For every version in `new_versions`, the workflow opens an issue titled:

```
New CANN release detected: <version>
```

The body is written once, when the issue is created: version, bulletin publish
time, usage hint, and the detected OBS directory for betas. Before creating an
issue, the workflow checks for an open issue with the same title; if one
exists, it is skipped. The existing title and body are not modified.

A maintainer comments on the issue with:

```
/release-cann <version>              # stable
/release-cann <version> <x.y.Tn>     # beta
```

`release_cann_agent.yml` generates the release branch; see
[release_generator.md](release_generator.md) for that part.

Once the version is covered by the repository (a tag, publish path, workflow
option line, or `supported_tags.md` heading contains it), the next monitor run
closes the issue with "is now covered". An issue is not closed because the
version dropped out of `new_versions`: a download-page failure, a newer latest
version, skipped history, or incomplete OBS packages leave the issue open.

Versions in `announced_not_buildable` do not get an issue; they only appear in
the workflow run summary. Issues are the notification channel: GitHub notifies
watchers according to their watch settings. The repository must have Issues
enabled, otherwise issue creation fails.

### Running locally

```bash
pip install -r cann_release_automation/requirements.txt
python3 cann_release_automation/monitor.py --check
```

The result goes to stdout; no output files are written. It is useful when
checking why a version was not reported:

```jsonc
{
  "new_versions": [
    {"version": "9.3.0", "publishTime": "2026/09/16", "oss_dir": ""}
  ],
  "announced_not_buildable": [
    {"version": "9.1.0-beta.2", "publishTime": "2026/07/09",
     "reason": "package set incomplete under 9.1.T7 (8/14 files missing)",
     "missing": ["Ascend-cann-310p-ops_9.1.0-beta.2_linux-aarch64.run"]}
  ],
  "covered_versions": ["9.2.2", "9.3.0-beta.1"]
}
```

Versions in `new_versions` are ready to build. Versions in
`announced_not_buildable` are announced, but their OBS package set is
incomplete; `missing` lists the missing files. `covered_versions` lists
versions in the merged sources that the repository already covers.

## Implementation

### Sources

The monitor merges two sources.

The **bulletin list** ([CANN bulletins](https://www.hiascend.com/productbulletins?tab=CANN))
is the complete release history and the authority for `publishTime`, which
drives the time floor used by the freshness check. A bulletin failure is fatal;
the history and the floor both depend on it.

The **download page** ([CANN downloads](https://www.hiascend.com/developer/download/community/result?module=cann))
is usually refreshed earlier and also carries the official OBS directory of
preview builds (`CANN x.y.Tn`) in its package list. The monitor merges the
page's latest release into the bulletin map, so a version can be found before
the bulletin catches up. The page is best-effort: a failure logs a warning and
the run continues on the bulletin. Its download links are only used to extract
the beta OBS directory; package completeness is still decided by the OBS HEAD
probes described below.

Bulletin names sometimes carry a `CANN ` prefix (for example
`CANN 9.3.0-beta.1`); the monitor strips it before comparing and reporting.

Stable directories are derived from the version (`CANN <version>`); beta
versions need the page hint or a directory scan for `x.y.Tn`.

### Version checks

A version enters `new_versions` only when all three checks pass. Versions
whose names match no `kinds` pattern in
`cann_release_automation/config/release_profiles.json` are skipped with a
warning; they are handled with the manual skill.

1. **The repository does not cover it yet.** A version is covered when it
   appears in any of:
   * a tag in `build_cann_arg.json` or `build_manylinux_arg.json`;
   * a path in `cann_publish_version.json` or
     `manylinux_publish_version.json`;
   * an `options:` line in the four build/push workflows;
   * a `### CANN <version>` heading in `supported_tags.md`.

   Matching uses the complete version number: `9.2.0-beta.2-910b-...` covers
   `9.2.0-beta.2` but not the later `9.2.0`. Otherwise a repository that
   shipped only betas would miss the stable announcement.

2. **It is fresh.** Either condition is enough:
   * the version sorts above the highest covered version (by version order,
     not by announcement date);
   * its bulletin was published after the latest `publishTime` among covered
     versions.

   The first condition catches a higher beta announced earlier. For example,
   with `9.1.1` (bulletin 2026/09/01) as the highest covered version,
   `9.2.0-beta.1` (bulletin 2026/08/11) is still reported. The second
   condition catches a lower-numbered patch published later, such as a
   `9.1.2` release after `9.2.0`. A version that fails both conditions is
   treated as skipped history and is not reported.

3. **Its OBS package set is complete.** The monitor needs toolkit, nnal, and
   the per-chip ops archive for every chip declared in
   `cann_release_automation/config/release_matrix.json` (the union of the
   `cann` and `manylinux` chips), on both aarch64 and x86_64:

   ```
   Ascend-cann-toolkit_<version>_linux-<arch>.run
   Ascend-cann-nnal_<version>_linux-<arch>.run
   Ascend-cann-<chip>-ops_<version>_linux-<arch>.run
   ```

   If any file is missing, the version goes to `announced_not_buildable` and
   only appears in the run summary. `9.1.0-beta.2` is an example: its
   910b/310p/A3/910 ops archives were never uploaded.

### Run flow

```mermaid
flowchart TD
    A[Daily run] --> B[Read bulletins]
    A --> C[Read download page]
    B --> D[Merge versions]
    C --> D
    D --> E{Already covered?}
    E -- yes --> F[Ignore]
    E -- no --> G{Fresh?}
    G -- no --> F
    G -- yes --> H{Full OBS package set?}
    H -- no --> I[announced_not_buildable<br/>run summary only]
    H -- yes --> J[new_versions]
    J --> P{Open issue with same title?}
    P -- yes --> Q[Keep existing issue]
    P -- no --> K[Create issue]

    A --> L[Check existing issues]
    L --> M{Repository covers version?}
    M -- no --> O[Keep open]
    M -- yes --> N[Close issue]
```

A bulletin failure stops the run before either branch runs.

### OBS probing

The HEAD probes recognise three answers:

| HEAD answer | Meaning |
|---|---|
| 200 | present |
| 403 / 404 (configurable) | missing |
| anything else, timeout, reset | unknown; retried with exponential backoff |

An unknown answer is never treated as missing. If every retry is still
unknown, the run fails; otherwise a gateway problem could hide a real release.

Each package is checked with an anonymous HEAD request. Stable versions use
`CANN <version>` directly. For betas, the monitor first uses the `x.y.Tn`
hint from the download page; without a hint it scans `CANN x.y.T1` through
`CANN x.y.T600`. The scan runs in batches of `workers` and stops at the first
complete directory. If `unknown_budget` candidates remain unclear, the scan
aborts instead of trying all 600 directories against an unreachable gateway.

```mermaid
flowchart TD
    A[Version] --> B{Stable or beta?}
    B -- stable --> C[Directory = CANN version]
    B -- beta --> D{Download page gives x.y.Tn?}
    D -- yes --> E[Directory = x.y.Tn]
    D -- no --> F[Scan T1..T600]
    F --> G{Complete directory found?}
    G -- yes --> E
    G -- no --> H{Unknown budget reached?}
    H -- no --> F
    H -- yes --> H2[Abort]
    C --> I[HEAD toolkit/nnal/ops]
    E --> I
    I --> J{HTTP response}
    J -- 200 --> K[Present]
    J -- 403/404 --> L[Missing]
    J -- other/timeout --> M[Retry]
    M --> N{Retries exhausted?}
    N -- no --> I
    N -- yes --> O[Fail, not missing]
```

Timeouts, concurrency, retries, backoff and `unknown_budget` live in
`cann_release_automation/config/release_profiles.json`; changing the policy does not
require code changes.

### Issue handling

The monitor only prints JSON; `check_cann_release.yml` creates and closes the
issues.

* For every `new_versions` version, look for an open issue with the exact
  title first; keep it if found, otherwise create one titled
  `New CANN release detected: <version>`.
* Deduplication uses an exact title match and only checks open issues. An
  `in:title` search alone would let `9.3.0` prefix-match `9.3.0-beta.1`, so the
  full title is compared. A manually closed issue for an uncovered version is
  recreated on the next run.
* The body is written once, with version, bulletin time, usage hint and the
  beta OBS directory.
* Every run checks existing issues. Only issues whose exact title starts with
  `New CANN release detected: ` and whose version is covered by the repository
  (`is_known`) are closed. Versions that are skipped or missing packages for
  the current matrix stay open.
* An empty or malformed bulletin response fails the run; it is never treated
  as "nothing new", and it closes no issues.

The workflow has `contents: read` and `issues: write`, and the
`cann-release-check` concurrency group keeps two runs from creating or closing
the same issue at the same time.

## FAQ

**The bulletin list does not mention 9.2.3; how did the monitor find it?**
The download page is usually updated first. The monitor merges the page's
latest release into the bulletin map, so it can report a version while the
bulletin is still behind.

**OBS already hosts the 9.2.3 packages; why was no issue opened?**
The monitor does not discover versions by scanning OBS. It takes a version
from the bulletin or the download page first, then checks the OBS packages. If
both sources are missing the version, existing packages are not enough. The
version may also have an incomplete package set for the current matrix, in
which case it only appears in the run summary. A manual `workflow_dispatch`
can confirm whether the latest data has been fetched.

**We have only shipped betas. Will the stable release be reported?**
Yes. Beta and stable versions are separate version numbers.
`9.2.0-beta.2-...` covers `9.2.0-beta.2` but not `9.2.0`, so the stable
announcement is still reported.

**Why is an empty bulletin response an error instead of "nothing new"?**
The bulletin list is the source of the complete history and the freshness
floor. Treating an empty response as "nothing new" could close existing
notifications by mistake. Empty, non-200, and malformed responses therefore
fail the run.

**Does a 403 or 404 always mean the package is missing?**
403/404 are configured as missing. Other statuses, timeouts and connection
resets are unknown and are retried. If they are still unknown after the
retries, the run fails; unknown is never treated as missing.

**How is the beta `x.y.Tn` directory found?**
The download page's URLs usually contain the official directory, for example
`CANN 9.3.T2`; if one is found, it is used directly. Otherwise the monitor
scans `x.y.T1` through `x.y.T600`, stops at the first complete directory, and
aborts when `unknown_budget` candidates stay unknown.

**Why don't the issues repeat or change every day?**
Deduplication uses an exact title match and only checks open issues, so an
open issue with the same title is not created again. The body is written only
on creation; later runs do not edit it. A manually closed issue for an
uncovered version is recreated on the next run. When the repository covers
the version, the next run closes the issue; leaving `new_versions` for any
other reason does not close it.

**Does the monitor build or publish images?**
No. It only reads the bulletins, the download page and OBS, and prints JSON.
`check_cann_release.yml` opens and closes issues; building and publishing stay
with the release workflow.

**What are the known limits?**
The bulletin endpoint is an internal gateway that requires a `Referer` and has
an undocumented payload; a shape change raises `BulletinAPIError` and needs a
code update. OBS availability relies on public-bucket HEAD responses, and the
beta scan assumes the `x.y.Tn` layout with a bound of 600 candidates. The
monitor only checks packaging completeness; it does not verify runtime
behaviour on an NPU.
