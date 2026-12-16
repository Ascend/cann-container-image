# CANN 发布生成器与触发器

[English](release_generator.md) | [简体中文](release_generator_zh.md)

`cann_release_automation/generator.py` 接收一个 CANN 版本，按 `release_matrix.json` 生成发布变更集：构建参数文件、Dockerfile、发布登记、四个 build/push 工作流的选项、`supported_tags.md` 和 OVERVIEW 文档块。`release_cann_agent.yml` 由 issue 评论触发，运行生成器、校验暂存内容并推送发布分支；打开 PR 仍由维护者完成。

## 使用方式

### 通过 issue 触发

在版本通知 issue 下评论：

```
/release-cann <version>                      # 正式版
/release-cann <version> <x.y.Tn>             # beta
/release-cann <version> [x.y.Tn] --force     # 覆盖已有分支
```

评论需要同时满足以下条件：位于标题为 `New CANN release detected: <version>` 的 issue 下；评论者经 GitHub collaborators API 校验具有仓库写权限（`permission` 为 `admin` 或 `write`；`author_association` 仅作预筛）；评论中的版本与 issue 标题一致；版本号和 link-id 通过正则校验。

`workflow_dispatch` 提供 `version`、`link_id` 和 `force` 三个输入，可绕过评论守卫，用于演练；触发者仍需具有仓库写权限。

工作流会生成 `release-cann-<version>` 分支并回帖 `compare` 链接。分支已存在时默认停止，除非显式传入 `--force`（`workflow_dispatch` 用 `force: true`）。未强制覆盖时，推送使用 `--force-with-lease`，运行期间被别人创建的同名分支也会让推送失败。PR 由维护者从该链接打开，工作流不自动创建 PR。

### 本地运行与试运行

在仓库根目录运行：

```
python3 cann_release_automation/generator.py <version> [--link-id <x.y.Tn>]
```

beta 版本需要传入 OBS 的 `x.y.Tn` 目录；正式版不能传。加上 `--dry-run` 只校验版本、构建矩阵、探测 OBS 并打印 tag 和将要修改的文件，不写入工作区，可用于评审矩阵变更或新增芯片。

## 实现

### 运行流程

```mermaid
flowchart TD
    A[/release-cann 或 workflow_dispatch/] --> B[校验版本和 link-id]
    B --> C[抓取上游基线并创建发布分支]
    C --> D[按 release_matrix.json 构建条目]
    D --> E[探测 OBS 包]
    E --> F[写入构建参数、Dockerfile、登记、workflow、文档]
    F --> G[生成器自检与暂存门禁]
    G --> H[提交并推送分支]
    H --> I[回帖 compare 链接]
```

### 生成内容

生成器会更新以下内容：

* `build_cann_arg.json` / `build_manylinux_arg.json`：只保留本次发布版本。这里不能追加历史版本，因为 `tools/template.py` 会按参数文件渲染全部条目，追加会导致旧版本被重复构建；历史 tag 仍保存在 publish JSON 中。
* `cann_publish_version.json` / `manylinux_publish_version.json`：前置写入本次 tag，保留历史。
* `cann/<tag>/Dockerfile`、`cann/<tag>-devel/Dockerfile` 和 `manylinux/<tag>/Dockerfile`。
* 四个 build/push 工作流的 `options:` 列表。
* `tools/template.py`：beta 的 `ALPHA_DICT`；Dockerfile 由该模板渲染。
* `supported_tags.md`：新版本小节。
* `OVERVIEW.md` / `OVERVIEW.zh.md`：标记块、tag 示例行以及 quick-start 中的版本引用。

### 发布矩阵

`cann_release_automation/config/release_matrix.json` 定义一次发布包含哪些组合：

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

生成器按列表顺序构建 `chips x os x py`。增删芯片、OS 或 Python 版本只需修改这一处配置，不需要改代码或手工编辑 arg 文件。上一个发布只提供条目顺序和格式模板，笛卡尔积始终来自这个文件。

与上一个发布的差异会打印出来（新增/删除的组合），但不会阻塞生成。`arches` 不是矩阵维度，一个 tag 会构建两个架构；`release_profiles.json` 中的可用性策略列出 OBS 必须存在的包。

### 文件格式

| 约定 | 位置 | 失败表现 |
|---|---|---|
| `        options:` 后跟 `          - <tag>` | 四个 build/push 工作流 | 报出期望的锚点，并提示更新生成器或工作流 |
| `ALPHA_DICT = { ... }` 以仅含 `}` 的行结尾 | `tools/template.py` | `EXIT_DRIFT`，附带期望形状 |
| JSON 必须字节可复现（`json.dump` indent 2 或 4，可选文件尾换行） | 四个参数/登记 JSON | `EXIT_FORMAT`；不会静默重排 |
| 每个 OVERVIEW 恰好一对 `<!-- RELEASED:BEGIN/END -->` 和 `<!-- LATEST:BEGIN/END -->` | `OVERVIEW.md`、`OVERVIEW.zh.md` | `EXIT_DRIFT`，提示补回标记或设置 `docs.mode=skip` |
| `### CANN <version>` 标题 | `supported_tags.md` | `EXIT_DRIFT` |

### OVERVIEW 文档块

`OVERVIEW.md` / `OVERVIEW.zh.md` 是散文式文档，其中只有两个由生成器维护的标记区域：

```
<!-- RELEASED:BEGIN --> ... <!-- RELEASED:END -->
<!-- LATEST:BEGIN -->  ... <!-- LATEST:END -->
```

标记之外可以自由修改。标记内由生成器写入发布语句、LATEST 标题、简介、表格和注释，并使用各语言自己的措辞和分隔符（`toolkit, ops, nnal` 与 `toolkit、ops、nnal`）。生成器还会更新 tag 命名示例行，以及 quick-start 中芯片注释和 `CANN_TAG=` 的版本引用，避免正文落后于 LATEST 块。

`cann_release_automation/config/release_profiles.json` 提供 `docs.mode`：`block` 重写标记块（默认）；`skip` 完全不动文档，适用于文档正在大改的时期，生成器会报告已跳过。

### 提交与推送

工作流先 checkout 当前仓库（使用 `RELEASE_PUSH_TOKEN`，完整 fetch），然后执行 `prepare_upstream_state.sh`：抓取 `UPSTREAM_REPO@UPSTREAM_REF`（默认 `Ascend/cann-container-image@main`）的完整历史，并在该提交上强制创建 `release-cann-<version>` 分支。生成器在这个基线上运行，因此发布变更集不包含自动化改动。

暂存门禁只添加发布相关路径（路径限定的 `git add -A -- ...`），并校验暂存集合非空且位于允许列表。生成的 Dockerfile 会继承模板中的行尾空格，因此空白检查排除 `cann/` 和 `manylinux/`；手写发布文件仍会检查。

提交使用 `RELEASE_GIT_NAME` / `RELEASE_GIT_EMAIL` 作为作者、提交者和 `Signed-off-by`。两者需要设置为 CLA 签署身份；未配置时会回退到 `<actor>@users.noreply.github.com`，可能导致 CLA 检查失败。

`RELEASE_PUSH_TOKEN` 是 secret，需要 Contents 和 Workflows 读写；`GITHUB_TOKEN` 不能修改 workflow 文件。`RELEASE_UPSTREAM_REPO` / `RELEASE_UPSTREAM_REF` 可选，默认值是上游 `main`。

工作流运行在哪个仓库，`release-cann-<version>` 就推送到哪个仓库；`compare` 链接始终指向 `UPSTREAM_REPO`。如果工作流在 fork 中运行，分支在 fork，PR 仍向上游提交。

### 退出码

| 退出码 | 含义 |
|---|---|
| 0 | 成功 |
| 2 | 策略拒绝（未知命名、beta 缺 link-id、正式版带 link-id） |
| 3 | 包不可用或探测无法判定 |
| 4 | 版本已被覆盖 |
| 5 | 漂移 / 仓库状态不一致（锚点、标记、矩阵形状） |
| 6 | 参数/登记 JSON 的格式无法被 `json.dump` 复现 |

## 验证

用声明式生成器重放了真实的 `9.2.0-beta.2` 发布提交（`a36525fb`，父提交 `814c9cfa`）：四个参数/登记 JSON、四个 workflow yml、`supported_tags.md`、`template.py` 以及标记区域内的 OVERVIEW 内容全部逐字节一致。差异只有预期的活数据（Python patch 版本发生了变化）；示例行和 `CANN_TAG` 现在也由生成器同步。

## 已知限制

* Beta 版本需要 OBS 的 `x.y.Tn` 目录，无法从版本号推导；监控器会发现该目录并打印在 issue 中，便于复制。
* 生成器只在 Ubuntu（CI）上运行，并依赖上述仓库布局；布局变化会在生成时以 drift 报出。
* 生成器只校验打包完整性，不验证 NPU 上的运行时行为。
