# 昇腾 CANN 

> [English](./OVERVIEW.md) | 中文

CANN（Compute Architecture for Neural Networks）是华为针对 AI 场景推出的异构计算架构，对上支持多种AI框架，对下服务AI处理器与编程，发挥承上启下的关键作用，是提升昇腾 AI 处理器计算效率的关键平台。

## 快速参考

- CANN 由 [CANN community](https://www.hiascend.com/cann) 维护

- 从哪里获取帮助

    - [AscendHub 镜像仓库](https://www.hiascend.com/developer/ascendhub)
    - [CANN 文档](https://www.hiascend.com/document/detail/zh/CANNCommunityEdition)
    - [昇腾开发者社区](https://www.hiascend.com/developer)
    - [问题反馈](https://github.com/Ascend/cann-container-image/issues)

---

## 镜像下载

<!-- RELEASED:BEGIN -->
CANN 最新版本 9.3.0-beta.2 已经发布，请前往 [镜像下载](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2) 获取。
<!-- RELEASED:END -->

---

## CANN 基础镜像 与 CANN 开发版镜像

CANN 基础镜像基于 Ubuntu 和 openEuler 操作系统构建，包含 CANN（Toolkit 开发套件、ops 算子包、NNAL 加速库）和 Python 环境。

CANN 开发版镜像基于 CANN 基础镜像构建，除 CANN 工具包和 Python 环境外，额外安装了部分操作系统工具（如 zip、vim、tree 等）、部分 Python 插件（如 wheel、pyyaml、setuptools 等）和 googletest。

---

## 支持的 Tags 及 Dockerfile 链接

### Tag 规范

CANN 镜像的所有 Tag 遵循以下格式：

```
<cann版本>-<芯片系列>-<操作系统>-<python版本>
```

| 字段 | 示例值 | 说明 |
|---|---|---|
| `cann版本` | `9.3.0-beta.2`, `9.2.3`, `9.2.1`,`9.2.0`, `9.2.0-beta.2`, `9.1.1`, `9.1.0`, `9.0.1`, `9.1.0-beta.3`, `9.0.0`, etc. | CANN 版本号 |
| `芯片系列` | `950`, `a3`, `910b`, `910`, `310p` | 目标昇腾芯片系列 |
| `操作系统` | `ubuntu22.04`、`openeuler24.03` | 基础操作系统 |
| `python版本` | `py3.10`、`py3.11`、`py3.12` | Python 版本 |
| `-devel` | `-devel` | 开发态镜像所具有的特殊标记后缀 |

<!-- LATEST:BEGIN -->
### 最新版本 CANN 9.3.0-beta.2

如下所示是CANN最新发布的 9.3.0-beta.2 版本的所有镜像，历史版本所有的 Tag 请参考 [Supported Tags](https://github.com/Ascend/cann-container-image/tree/main/supported_tags.md)

| Tag | Dockerfile | 镜像内容 |
|---|---|----|
| [`9.3.0-beta.2-310p-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-ubuntu22.04-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-310p-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-openeuler24.03-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-910-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-ubuntu22.04-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-910-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-openeuler24.03-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-910b-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-ubuntu22.04-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-910b-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-openeuler24.03-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-950-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-ubuntu22.04-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-950-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-openeuler24.03-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-a3-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-ubuntu22.04-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-a3-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-openeuler24.03-py3.12/Dockerfile) | toolkit、ops、nnal |
| [`9.3.0-beta.2-310p-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-310p-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-openeuler24.03-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-910-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-910-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-openeuler24.03-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-910b-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-910b-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-openeuler24.03-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-950-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-950-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-openeuler24.03-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-a3-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |
| [`9.3.0-beta.2-a3-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-openeuler24.03-py3.12-devel/Dockerfile) | toolkit、ops、nnal、os-tool、Python-plugin、googletest |

> 注：在 aarch64 架构下，`9.3.0-beta.2-950-*` 镜像额外包含 URMA（Unified RoCE Message Access，统一 RoCE 消息访问）用于 RoCE 分布式通信；x86_64 镜像不包含。
<!-- LATEST:END -->

---

## 快速开始

### 前置要求

#### 安装驱动

主机上必须安装与容器内 CANN 版本兼容的昇腾 NPU 驱动。请访问 [CANN 版本配套网站](https://www.hiascend.com/developer/download/compatibility)了解驱动与 CANN 版本的对应关系。

### 运行 CANN 容器

请根据您的产品型号与主机架构，点击展开对应的运行命令：

<details open>
<summary><b>A3，910b，910 和 310p</b></summary>

```bash
# A3、910b、910、310P 使用不同的镜像 Tag，请根据实际芯片系列修改 CANN_TAG：
#   A3:   9.3.0-beta.2-a3-ubuntu22.04-py3.12
#   910b: 9.3.0-beta.2-910b-ubuntu22.04-py3.12
#   910:  9.3.0-beta.2-910-ubuntu22.04-py3.12
#   310P: 9.3.0-beta.2-310p-ubuntu22.04-py3.12
export CANN_REPO=swr.cn-south-1.myhuaweicloud.com/ascendhub/cann
export CANN_TAG=9.3.0-beta.2-a3-ubuntu22.04-py3.12

docker run \
    --name cann_container \
    --device /dev/davinci0 \
    --device /dev/davinci_manager \
    --device /dev/devmm_svm \
    --device /dev/hisi_hdc \
    -v /usr/local/dcmi:/usr/local/dcmi \
    -v /usr/local/bin/npu-smi:/usr/local/bin/npu-smi \
    -v /usr/local/Ascend/driver/lib64/:/usr/local/Ascend/driver/lib64/ \
    -v /usr/local/Ascend/driver/version.info:/usr/local/Ascend/driver/version.info \
    -v /etc/ascend_install.info:/etc/ascend_install.info \
    -it $CANN_REPO:$CANN_TAG bash
```

</details>

<details>
<summary><b>950 系列（aarch64 架构）</b></summary>

```bash
export CANN_REPO=swr.cn-south-1.myhuaweicloud.com/ascendhub/cann
export CANN_TAG=9.3.0-beta.2-950-openeuler24.03-py3.12

docker run \
    --name cann_container \
    --device /dev/davinci0 \
    --device /dev/davinci_manager \
    --device /dev/hisi_hdc \
    --device /dev/ummu \
    --device /dev/uburma \
    -v /usr/local/dcmi:/usr/local/dcmi \
    -v /usr/local/bin/npu-smi:/usr/local/bin/npu-smi \
    -v /usr/local/Ascend/driver/lib64/:/usr/local/Ascend/driver/lib64/ \
    -v /usr/local/Ascend/driver/version.info:/usr/local/Ascend/driver/version.info \
    -v /etc/ascend_install.info:/etc/ascend_install.info \
    -it $CANN_REPO:$CANN_TAG bash
```

</details>

<details>
<summary><b>950 系列（x86_64 架构）</b></summary>

```bash
export CANN_REPO=swr.cn-south-1.myhuaweicloud.com/ascendhub/cann
export CANN_TAG=9.3.0-beta.2-950-ubuntu22.04-py3.12

docker run \
    --name cann_container \
    --device /dev/davinci0 \
    --device /dev/davinci_manager \
    --device /dev/hisi_hdc \
    -v /usr/local/dcmi:/usr/local/dcmi \
    -v /usr/local/bin/npu-smi:/usr/local/bin/npu-smi \
    -v /usr/local/Ascend/driver/lib64/:/usr/local/Ascend/driver/lib64/ \
    -v /usr/local/Ascend/driver/version.info:/usr/local/Ascend/driver/version.info \
    -v /etc/ascend_install.info:/etc/ascend_install.info \
    -it $CANN_REPO:$CANN_TAG bash
```

</details>

### 如何本地构建
```bash
git clone https://github.com/Ascend/cann-container-image.git
cd cann-container-image
export CANN_REPO=my-cann
export CANN_TAG=9.3.0-beta.2-a3-ubuntu22.04-py3.12
#需安装buildx
docker buildx build -t $CANN_REPO:$CANN_TAG -f cann/$CANN_TAG/Dockerfile .
```

## 安全风险

在运行容器时，需要注意以下安全风险：

- 使用 `root` 用户运行：容器默认以 `root` 用户身份运行，可能带来安全隐患。建议在生产环境中创建非特权用户来运行应用程序。

- 缺少 CPU 和内存资源限制：未设置资源限制可能导致容器消耗过多系统资源，影响宿主机性能。建议使用 `--cpus` 和 `--memory` 参数限制资源使用。

- 设备使用 `rwm` 权限：为 NPU 设备分配了读写和 `mknod` 权限，虽然功能运行需要，但在安全敏感环境中应谨慎评估权限范围。


## 许可证

查看这些镜像中包含的 CANN 系列软件的[许可证信息](https://www.hiascend.com/legal/cannua-download?isNewCon=true)。

与所有容器镜像一样，预装软件包（Python、系统库等）可能受其自身许可证约束。