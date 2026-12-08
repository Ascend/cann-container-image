# Atlas CANN

> English | [中文](./OVERVIEW.zh.md)

CANN (Compute Architecture for Neural Networks) is a heterogeneous computing architecture launched by Huawei for AI scenarios. It supports multiple AI frameworks on the upper layer and serves AI processors and programming on the lower layer, acting as a key bridge and a key platform for improving the computing efficiency of Atlas AI processors.

## Quick Reference

- CANN is maintained by 
    
    [CANN community](https://www.hiascend.com/eng/cann)

- Where to get help
    
    - [AscendHub Image Registry](https://www.hiascend.com/en-sg/developer/ascendhub)
    - [CANN Documentation](https://www.hiascend.com/document/detail/en/CANNCommunityEdition)
    - [Ascend Community](https://www.hiascend.com/en-sg/)
    - [Issue Tracker](https://github.com/Ascend/cann-container-image/issues)

---

## Image Download

<!-- RELEASED:BEGIN -->
CANN 9.3.0-beta.2 has been released. Please visit the [Mirror Download](https://quay.io/repository/ascend/cann?tab=tags) page to obtain it.
<!-- RELEASED:END -->

---

## CANN Base Container Images && CANN Development Container Images

The CANN base images are built on Ubuntu and openEuler operating systems. They include the CANN toolkit (Toolkit development suite, ops operator package, NNAL acceleration library) and the Python environment.

CANN Development Container Images are built on CANN Base Container Images. In addition to the CANN toolkit suite and Python runtime environment, they come with extra OS utilities(such as zip, vim, tree, etc.), selected Python plugins(such as wheel, pyyaml, setuptools, etc.), and GoogleTest pre-installed.

---

## Supported Tags and Dockerfile Links

### Tag Naming Rules

CANN Tags follow this pattern:

```
<cann_version>-<chip_series>-<os>-<python_version>
```

| Field | Example Values | Description |
|---|---|---|
| `cann-version` | `9.3.0-beta.2`, `9.2.3`, `9.2.1`,`9.2.0`, `9.2.0-beta.2`, `9.1.1`, `9.1.0`, `9.0.1`, `9.1.0-beta.3`, `9.0.0`, etc. | CANN version number |
| `chip-series` | `950`, `a3`, `910b`, `910`, `310p` | Target Atlas chip series |
| `os` | `ubuntu22.04`, `openeuler24.03` | Base operating system |
| `python-version` | `py3.10`, `py3.11`, `py3.12` | Python version |
| `-devel` | `-devel` | Optional suffix, representing a development image |



<!-- LATEST:BEGIN -->
### LATEST CANN 9.3.0-beta.2

For tags associated with historical versions, please refer to [Supported Tags](https://github.com/Ascend/cann-container-image/tree/main/supported_tags.md).

| Tag | Dockerfile | content |
|---|---|---|
| [`9.3.0-beta.2-310p-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-ubuntu22.04-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-310p-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-openeuler24.03-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-910-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-ubuntu22.04-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-910-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-openeuler24.03-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-910b-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-ubuntu22.04-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-910b-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-openeuler24.03-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-950-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-ubuntu22.04-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-950-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-openeuler24.03-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-a3-ubuntu22.04-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-ubuntu22.04-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-ubuntu22.04-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-a3-openeuler24.03-py3.12`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-openeuler24.03-py3.12) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-openeuler24.03-py3.12/Dockerfile) | toolkit, ops, nnal |
| [`9.3.0-beta.2-310p-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-310p-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-310p-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-310p-openeuler24.03-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-910-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-910-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910-openeuler24.03-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-910b-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-910b-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-910b-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-910b-openeuler24.03-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-950-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-950-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-950-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-950-openeuler24.03-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-a3-ubuntu22.04-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-ubuntu22.04-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-ubuntu22.04-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |
| [`9.3.0-beta.2-a3-openeuler24.03-py3.12-devel`](https://www.hiascend.com/developer/ascendhub/detail/17da20d1c2b6493cb38765adeba85884?version=9.3.0-beta.2-a3-openeuler24.03-py3.12-devel) | [Dockerfile](https://github.com/Ascend/cann-container-image/blob/main/cann/9.3.0-beta.2-a3-openeuler24.03-py3.12-devel/Dockerfile) | toolkit, ops, nnal, os-tool, Python-plugin, googletest |

> Note: On aarch64, the `9.3.0-beta.2-950-*` images additionally include URMA (Unified RoCE Message Access) for RoCE-based distributed communication; x86_64 images do not include it.
<!-- LATEST:END -->

---

## Quick Start

### Prerequisites

#### Install Driver

An Atlas NPU driver compatible with the CANN version inside the container must be installed on the host. Please visit the [CANN compatibility site](https://www.hiascend.com/en/developer/download/compatibility) for the correspondence between driver and CANN versions.

### Run a CANN Container

Click to expand the run command for your product model and host architecture:

<details open>
<summary><b>A3, 910b, 910 and 310p</b></summary>

```bash
# A3, 910b, 910 and 310P use different image tags. Change CANN_TAG according to your chip series:
#   A3:   9.3.0-beta.2-a3-ubuntu22.04-py3.12
#   910b: 9.3.0-beta.2-910b-ubuntu22.04-py3.12
#   910:  9.3.0-beta.2-910-ubuntu22.04-py3.12
#   310P: 9.3.0-beta.2-310p-ubuntu22.04-py3.12
export CANN_REPO=quay.io/ascend/cann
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
<summary><b>950 Series (aarch64)</b></summary>

```bash
export CANN_REPO=quay.io/ascend/cann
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
<summary><b>950 Series (x86_64)</b></summary>

```bash
export CANN_REPO=quay.io/ascend/cann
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

### How to Build Locally
```bash
git clone https://github.com/Ascend/cann-container-image.git
cd cann-container-image
export CANN_REPO=my-cann
export CANN_TAG=9.3.0-beta.2-a3-ubuntu22.04-py3.12
# need to install buildx
docker buildx build -t $CANN_REPO:$CANN_TAG -f cann/$CANN_TAG/Dockerfile .
```

## Security Risks
When running containers with these images, be aware of the following security risks:

- Running as the `root` user: Containers run as the `root` user by default, which can introduce security risks. In production environments, it is recommended to create a non-privileged user to run the application.

- Lack of CPU and memory resource limits: Not setting resource limits may cause a container to consume excessive system resources and affect host performance. It is recommended to use the `--cpus` and `--memory` parameters to limit resource usage.

- Device use with `rwm` permissions: The NPU device is assigned read, write, and `mknod` permissions. Although these are required for functionality, the scope of permissions should be carefully evaluated in security-sensitive environments.

## License

View the [license information](https://www.hiascend.com/en/legal/cannua-download?isNewCon=true) for CANN software included in these images.

As with all container images, pre-installed packages (Python, system libraries, etc.) may be subject to their own licenses.
