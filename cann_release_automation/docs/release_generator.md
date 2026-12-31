# CANN release generator and trigger

[English](release_generator.md) | [简体中文](release_generator_zh.md)

`cann_release_automation/generator.py` takes a CANN version and builds the release
change-set from `release_matrix.json`: build arg files, Dockerfiles, publish
registries, option lists in the four build/push workflows, `supported_tags.md`,
and the OVERVIEW blocks. `release_cann_agent.yml` runs the generator from an
issue comment, gates the staged set, and pushes the release branch; the
maintainer opens the PR.

## Usage

### Issue trigger

Comment on the version notification issue:

```
/release-cann <version>                      # stable
/release-cann <version> <x.y.Tn>             # beta
/release-cann <version> [x.y.Tn] --force     # overwrite an existing branch
```

The comment is accepted only when all of the following hold: the issue title is
`New CANN release detected: <version>`, the commenter has repository write
access verified through the GitHub collaborators API (`permission` is `admin` or
`write`; `author_association` is only a pre-filter), the version equals the
issue title's version, and both the version and link-id pass their regexes.

`workflow_dispatch` provides `version`, `link_id` and `force` inputs and
bypasses the comment guard for rehearsals; the triggering actor must still have
repository write access.

The workflow creates a `release-cann-<version>` branch and replies with a
`compare` link. If the branch already exists, the run stops unless `--force`
(or `force: true` for `workflow_dispatch`) is given. Without `--force`, the
push uses `--force-with-lease`, so a branch created during the run also blocks
the push. The maintainer opens the PR from that link; the workflow does not
open it automatically.

### Local runs and dry run

Run from the repository root:

```
python3 cann_release_automation/generator.py <version> [--link-id <x.y.Tn>]
```

Beta versions require the OBS `x.y.Tn` directory; stable versions must not
provide one. With `--dry-run`, the generator validates the version, builds the
matrix, probes OBS and prints every tag plus the files it would change, without
writing to the tree. This is useful when reviewing a matrix change or a new
chip.

## Implementation

### Run flow

```mermaid
flowchart TD
    A[/release-cann or workflow_dispatch/] --> B[Validate version and link-id]
    B --> C[Fetch upstream base and create release branch]
    C --> D[Build entries from release_matrix.json]
    D --> E[Probe OBS packages]
    E --> F[Write arg files, Dockerfiles, registries, workflows, docs]
    F --> G[Generator self-check and staging gate]
    G --> H[Commit and push the branch]
    H --> I[Reply with the compare link]
```

### Generated files

The generator updates:

* `build_cann_arg.json` / `build_manylinux_arg.json`: only the version being
  released. Historical entries are not appended here: `tools/template.py`
  renders every entry in the arg files, so appending old versions would rebuild
  them. Historical tags remain in the publish registries.
* `cann_publish_version.json` / `manylinux_publish_version.json`: the new tags
  are prepended and the history is kept.
* `cann/<tag>/Dockerfile`, `cann/<tag>-devel/Dockerfile` and
  `manylinux/<tag>/Dockerfile`.
* The `options:` lists in the four build/push workflows.
* `tools/template.py`: the beta `ALPHA_DICT`; Dockerfiles are rendered from
  its templates.
* `supported_tags.md`: a section for the new version.
* `OVERVIEW.md` / `OVERVIEW.zh.md`: marker blocks, the tag example row, and
  version references in the quick-start.

### Release matrix

`cann_release_automation/config/release_matrix.json` defines what a release contains:

```jsonc
{
  "cann": {
    "chips": ["310p", "910", "910b", "A3", "950"],
    "os": [{"name": "ubuntu", "version": "22.04"},
           {"name": "openeuler", "version": "24.03"}],
    "py_versions": ["3.10", "3.11", "3.12"]
  },
  "manylinux": {
    "chips": ["950", "910b", "310p", "A3"],
    "os": [{"name": "manylinux", "version": "2_34"}],
    "py_versions": ["3.10", "3.11", "3.12"]
  }
}
```

The generator builds `chips x os x py` in the listed order. Adding or removing
a chip, OS or Python version is a one-line config change; no code change or
manual arg-file edit is needed. The previous release supplies only entry
ordering and formatting templates; the cartesian product always comes from
this file.

Differences against the previous release are printed (added/dropped
combinations) but do not block generation. `arches` is not a matrix dimension:
one tag builds both architectures, and the availability policy in
`release_profiles.json` lists the OBS packages that must exist.

### File formats

| Contract | Where | Failure |
|---|---|---|
| `        options:` followed by `          - <tag>` | the four build/push workflows | reports the expected anchor and asks to update the generator or workflow |
| `ALPHA_DICT = { ... }` ending with a `}`-only line | `tools/template.py` | `EXIT_DRIFT` with the expected shape |
| byte-reproducible JSON (`json.dump` indent 2 or 4, optional EOF newline) | the four arg/registration JSON files | `EXIT_FORMAT`; no silent reformatting |
| exactly one `<!-- RELEASED:BEGIN/END -->` and one `<!-- LATEST:BEGIN/END -->` pair per OVERVIEW | `OVERVIEW.md`, `OVERVIEW.zh.md` | `EXIT_DRIFT`; re-add the markers or set `docs.mode=skip` |
| `### CANN <version>` heading | `supported_tags.md` | `EXIT_DRIFT` |

### OVERVIEW blocks

`OVERVIEW.md` / `OVERVIEW.zh.md` are prose documents with two marker regions
owned by the generator:

```
<!-- RELEASED:BEGIN --> ... <!-- RELEASED:END -->
<!-- LATEST:BEGIN -->  ... <!-- LATEST:END -->
```

Everything outside the markers can be edited freely. Inside, the generator
writes the released sentence, the LATEST heading, introduction, table and note,
using each document's own wording and separators (`toolkit, ops, nnal` vs
`toolkit、ops、nnal`). It also refreshes the tag-naming example row and the
version references in the quick-start chip comments and `CANN_TAG=` samples so
the prose cannot lag behind the LATEST block.

`cann_release_automation/config/release_profiles.json` provides `docs.mode`: `block`
rewrites the marker blocks (default); `skip` leaves the docs untouched, which is
useful during a documentation rewrite. The generator reports when it skips.

### Commit and push

The workflow checks out the current repository with `RELEASE_PUSH_TOKEN` and a
full fetch, then runs `prepare_upstream_state.sh`: it fetches
`UPSTREAM_REPO@UPSTREAM_REF` (default `Ascend/cann-container-image@main`) with
full history and force-creates `release-cann-<version>` at that commit. The
generator runs from this base, so the release change-set contains no
automation changes.

The staging gate adds only release-owned paths (a path-scoped
`git add -A -- ...`) and verifies that the staged set is non-empty and entirely
within the allowlist. Generated Dockerfiles inherit trailing whitespace from
the templates, so the whitespace check excludes `cann/` and `manylinux/`;
hand-edited release files are still checked.

The commit uses `RELEASE_GIT_NAME` / `RELEASE_GIT_EMAIL` for the author,
committer and `Signed-off-by`. Both must be set to the CLA identity; otherwise
the workflow falls back to `<actor>@users.noreply.github.com`, which may fail
the CLA check.

`RELEASE_PUSH_TOKEN` is a secret and needs Contents and Workflows read/write;
`GITHUB_TOKEN` cannot update workflow files. `RELEASE_UPSTREAM_REPO` /
`RELEASE_UPSTREAM_REF` are optional and default to upstream `main`.

The release branch is pushed to the repository running the workflow; the
`compare` link always targets `UPSTREAM_REPO`. If the workflow runs in a fork,
the branch stays in the fork and the PR still targets upstream.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | success |
| 2 | policy reject (unknown naming, beta without link-id, stable with link-id) |
| 3 | packages unavailable or probe inconclusive |
| 4 | version already covered |
| 5 | drift / inconsistent repository state (anchors, markers, matrix shape) |
| 6 | an arg/registration JSON file cannot be reproduced by `json.dump` |

## Verification

The declarative generator was replayed against the real `9.2.0-beta.2` release
commit (`a36525fb`, parent `814c9cfa`): the four arg/registration JSON files,
the four workflow ymls, `supported_tags.md`, `template.py` and the marker-fenced
OVERVIEW content came out byte-identical. The only differences were the
expected live inputs (the Python patch version moved on); the tag examples and
`CANN_TAG` samples are now refreshed by the generator as well.

## Known limits

* Beta versions need the OBS `x.y.Tn` directory, which cannot be derived from
  the version string; the monitor finds it and prints it in the issue for
  copy-paste.
* The generator is Ubuntu-only (CI) and expects the repository layouts above;
  a layout change is reported as drift at generation time.
* It validates packaging, not runtime behaviour on an NPU.
