# CANN 版本监控

[English](cann_release_monitor.md) | [简体中文](cann_release_monitor_zh.md)

`cann_release_automation/monitor.py` 每天检查 CANN 公告和下载页，找出仓库尚未发布的版本，并确认 OBS 上的软件包是否齐全。检查结果输出为 JSON，由 GitHub Actions 创建 issue；维护者在 issue 中评论 `/release-cann` 后，进入镜像发布流程。

## 使用方式

### 自动运行

`.github/workflows/check_cann_release.yml` 每天 01:23 UTC 运行一次，也可以在 Actions 中通过 `workflow_dispatch` 手动触发。

工作流会为 `new_versions` 中的每个版本创建一个 issue，标题固定为：

```
New CANN release detected: <version>
```

issue 正文只在创建时写入，包含版本、公告时间、使用提示；beta 版本还会带上自动探测到的 OBS 目录。创建前会检查是否已有同标题的 open issue，存在则跳过，不重复创建，也不修改原标题。

维护者在 issue 中评论：

```
/release-cann <version>              # 正式版
/release-cann <version> <x.y.Tn>     # beta
```

`release_cann_agent.yml` 负责生成发布分支，具体流程见 [release_generator.md](release_generator.md)。

版本进入仓库后（tag、publish 路径、workflow 选项或 `supported_tags.md` 中任意一处出现该版本），下一次监控运行会关闭对应 issue 并评论“已覆盖”。版本从 `new_versions` 消失不会导致关闭：下载页失败、更新到下一版、跳过历史或 OBS 包不齐时，issue 保持打开。

`announced_not_buildable` 中的版本不会创建 issue，只写入工作流运行摘要。issue 是通知渠道，GitHub 会根据 watch 设置通知本仓库的订阅者。仓库需要启用 Issues，否则创建 issue 会失败。

### 本地运行

```bash
pip install -r cann_release_automation/requirements.txt
python3 cann_release_automation/monitor.py --check
```

输出为 JSON，只打印到 stdout，不写输出文件；可用于排查版本未被发现的原因：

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

`new_versions` 中的版本可以发版；`announced_not_buildable` 中的版本已公告，但 OBS 包不齐，`missing` 列出缺失文件；`covered_versions` 是合并数据源中仓库已经覆盖的版本。

## 实现

### 数据来源

监控器合并两个来源。

**公告列表**（[CANN 公告](https://www.hiascend.com/productbulletins?tab=CANN)）是完整的发布历史，也是 `publishTime` 的权威来源，用于判断“足够新”的时间下限。公告接口失败时整个运行失败，不会降级，因为历史和时间下限都依赖它。

**下载页**（[CANN 下载](https://www.hiascend.com/developer/download/community/result?module=cann)）通常比公告更新更早，页面的 packageList 中还会给出预览版的官方 OBS 目录（`CANN x.y.Tn`）。监控器会把下载页的最新版本并入公告字典，因此公告尚未更新时也能发现新版本。下载页是 best-effort 来源：请求失败只记录警告，继续使用公告源；页面中的下载链接只用于提取 beta 的 OBS 目录，包是否齐全仍由 OBS HEAD 探测判断。

公告中的版本名有时带 `CANN ` 前缀（例如 `CANN 9.3.0-beta.1`），监控器会先去掉前缀，再按版本号比较和输出。

稳定版的目录由版本号直接推导（`CANN <version>`）；beta 的 `x.y.Tn` 目录无法推导，需要使用下载页的提示或扫描。

### 版本判断

一个版本需要同时满足以下条件，才会进入 `new_versions`。版本名匹配不上 `cann_release_automation/config/release_profiles.json` 中任何 `kinds` 规则的，会记一条警告并跳过，由人工按 skill 处理。

1. **仓库尚未覆盖。** 版本号出现在以下任一位置，即视为已覆盖：
   * `build_cann_arg.json` 或 `build_manylinux_arg.json` 中的 tag；
   * `cann_publish_version.json` 或 `manylinux_publish_version.json` 中的路径；
   * 四个 build/push 工作流中的 `options:` 行；
   * `supported_tags.md` 中的 `### CANN <version>` 标题。

   匹配按完整版本号进行：`9.2.0-beta.2-910b-...` 只覆盖 `9.2.0-beta.2`，不会覆盖之后的 `9.2.0` 正式版。否则，只发布过 beta 的仓库会漏掉正式版公告。

2. **版本足够新。** 满足以下任意一条即可：
   * 版本号高于已覆盖版本中的最高版本（按版本号排序，不参考公告时间）；
   * 公告时间晚于已覆盖版本中最晚的 `publishTime`。

   第一个条件用于捕获“版本号更高、但公告更早”的 beta。例如当前最高已覆盖版本为 `9.1.1`（公告 2026/09/01），公告中出现 `9.2.0-beta.1`（公告 2026/08/11）：公告时间更早，但版本号更高，仍会报告。

   第二个条件用于捕获“版本号更低、但发布更晚”的补丁版本。例如 `9.2.0` 已覆盖后，又发布了 `9.1.2`。

   两个条件都不满足的版本视为已跳过的历史，不再报告。

3. **OBS 包齐全。** 需要 toolkit、nnal，以及 `cann_release_automation/config/release_matrix.json` 中声明的每个芯片（`cann` 和 `manylinux` 芯片的并集）的 ops 包，aarch64 和 x86_64 两个架构都要有：

   ```
   Ascend-cann-toolkit_<version>_linux-<arch>.run
   Ascend-cann-nnal_<version>_linux-<arch>.run
   Ascend-cann-<chip>-ops_<version>_linux-<arch>.run
   ```

   缺失任意一个包，版本会进入 `announced_not_buildable`，只写入运行摘要，不创建 issue。例如 `9.1.0-beta.2` 缺少 910b/310p/A3/910 的 ops 包。

### 运行流程

```mermaid
flowchart TD
    A[每天运行] --> B[读取公告列表]
    A --> C[读取下载页]
    B --> D[合并版本]
    C --> D
    D --> E{仓库已覆盖?}
    E -- 是 --> F[忽略]
    E -- 否 --> G{足够新?}
    G -- 否 --> F
    G -- 是 --> H{OBS 包齐全?}
    H -- 否 --> I[announced_not_buildable<br/>仅写入运行摘要]
    H -- 是 --> J[new_versions]
    J --> P{同标题 open issue 已存在?}
    P -- 是 --> Q[保留原 issue]
    P -- 否 --> K[创建 issue]

    A --> L[检查已有 issue]
    L --> M{仓库已覆盖该版本?}
    M -- 否 --> O[保持打开]
    M -- 是 --> N[关闭 issue]
```

公告接口失败时，运行会直接失败，不会进入创建或关闭 issue 的步骤。

### OBS 探测

HEAD 探测结果分为三类：

| HEAD 响应 | 含义 |
|---|---|
| 200 | 存在 |
| 403 / 404（可配置） | 缺失 |
| 其它状态码、超时、连接重置 | 未知，按指数退避重试 |

未知结果不会被当作缺失。重试结束后仍为未知时，运行会失败；否则网关异常可能导致真实发布被误判为缺失。

探测对每个包发送匿名 HEAD 请求。稳定版直接使用 `CANN <version>` 目录；beta 先使用下载页提供的 `x.y.Tn` 目录，没有提示时再扫描 `CANN x.y.T1` 到 `CANN x.y.T600`。扫描按 `workers` 并发分批，找到第一个完整目录后停止；如果 `unknown_budget` 个候选目录都无法判定，立即中止，避免网关不可达时扫描全部 600 个目录。

```mermaid
flowchart TD
    A[版本] --> B{稳定版还是 beta?}
    B -- 稳定版 --> C[目录 = CANN 版本号]
    B -- beta --> D{下载页给出 x.y.Tn?}
    D -- 是 --> E[目录 = x.y.Tn]
    D -- 否 --> F[扫描 T1..T600]
    F --> G{找到完整目录?}
    G -- 是 --> E
    G -- 否 --> H{unknown 超预算?}
    H -- 否 --> F
    H -- 是 --> H2[中止]
    C --> I[HEAD toolkit/nnal/ops]
    E --> I
    I --> J{HTTP 响应}
    J -- 200 --> K[存在]
    J -- 403/404 --> L[缺失]
    J -- 其它/超时 --> M[重试]
    M --> N{重试耗尽?}
    N -- 否 --> I
    N -- 是 --> O[失败，不视为缺失]
```

超时、并发、重试、退避和 `unknown_budget` 均在 `cann_release_automation/config/release_profiles.json` 中配置，修改配置不需要改动代码。

### issue 处理

监控器只输出 JSON，issue 的创建和关闭由 `check_cann_release.yml` 完成。

* 对每个 `new_versions` 版本，先查找同标题的 open issue；存在则保留，不存在才创建，标题固定为 `New CANN release detected: <version>`。
* 去重按标题完全匹配，并且只检查 open issue。仅使用 `in:title` 搜索时，`9.3.0` 会前缀匹配到 `9.3.0-beta.1`，因此还需要比较完整标题。手动关闭一个尚未发布的 issue 后，下一次运行会重新创建。
* 正文只在创建时写入，包含版本、公告时间、使用提示和 beta 的 OBS 目录。
* 每次运行都会检查已有 issue。只有标题精确以 `New CANN release detected: ` 开头、且版本已被仓库覆盖（`is_known`）的 issue 才会关闭；被跳过或当前矩阵下包不齐的版本保持打开。
* 公告接口返回空或结构异常时，运行失败，不将空结果视为“没有新版本”，也不关闭任何 issue。

工作流使用 `contents: read` 和 `issues: write` 权限，并通过 `cann-release-check` 并发组串行化，避免两次运行同时创建或关闭同一个 issue。

## 常见问题

**公告中还没有 9.2.3，监控器为什么能发现？**
下载页通常比公告更新更早。监控器会合并下载页的最新版本，因此公告滞后时仍能发现新版本。

**OBS 上已有 9.2.3 的包，为什么没有创建 issue？**
监控器不通过遍历 OBS 来发现版本，而是先从公告或下载页取得版本号，再检查对应版本的 OBS 包。OBS 上存在包但两个来源都未出现该版本时，不会创建 issue。另一个原因是版本在当前矩阵下包不齐，此时只会写入运行摘要；也可以手动触发 `workflow_dispatch`，确认是否已经取到最新数据。

**仓库只发布过 beta，正式版还会再次提醒吗？**
会。beta 和正式版使用不同的版本号，`9.2.0-beta.2-...` 只覆盖 `9.2.0-beta.2`，不会覆盖 `9.2.0`。

**公告接口返回空为什么按错误处理？**
公告列表是完整历史和发布时间下限的来源。将空结果视为“没有新版本”可能导致已有 issue 被误关；因此空结果、非 200 响应和异常结构都会使运行失败。

**HEAD 返回 403 或 404 是否一定表示包缺失？**
403/404 在配置中视为缺失；其他状态码、超时和连接重置视为未知，会进行重试。重试后仍为未知时，运行失败，不会将未知结果当作缺失。

**beta 的 `x.y.Tn` 目录如何确定？**
下载页的下载链接中通常包含官方目录（例如 `CANN 9.3.T2`），能够提取时直接使用；提取不到时扫描 `x.y.T1` 到 `x.y.T600`，找到第一个完整目录后停止。`unknown_budget` 用于在网关不可达时尽快中止。

**issue 为什么不会每天重复或改写？**
去重按标题完全匹配，并且只检查 open issue；同标题 issue 已存在时不会重复创建，正文也只在创建时写入。手动关闭尚未发布的 issue 后，下一次运行会重新创建；仓库覆盖该版本后，下一次运行会关闭对应 issue，因其它原因离开 `new_versions` 不会关闭。

**监控器会构建或发布镜像吗？**
不会。监控器只读取公告、下载页和 OBS，并输出 JSON；issue 的创建和关闭由工作流负责，镜像构建和发布仍由后续发布流程完成。

**已知限制有哪些？**
公告接口是内部网关，需要 `Referer`，payload 没有公开文档；接口结构变化会抛出 `BulletinAPIError`，需要更新代码。OBS 探测依赖公共桶的 HEAD 响应；beta 扫描假设 `x.y.Tn` 目录结构，最多扫描 600 个候选。监控器只校验打包完整性，不验证 NPU 上的运行时行为。
