#!/usr/bin/env bash
# Prints the content-addressed ref of the shared build base image.
#
# Both the stage-base job (the only writer for trusted runs) and the build jobs (readers) call
# this, so the producer and the consumers always agree on the tag. Keep the hashing input list
# identical on both sides: adding something here changes every ref.
#
# Usage: cann_base_ref.sh <os_tag> <os_version> <arch> <py_version> [suffix]
set -euo pipefail

OS_TAG=${1:?os_tag required}
OS_VERSION=${2:?os_version required}
ARCH=${3:?arch required}
PY_VERSION=${4:?py_version required}
SUFFIX=${5:-}

REGISTRY=${REGISTRY:-swr.cn-north-12.myhuaweicloud.com/atlas_inference/cann}

# The Dockerfile content is the only hash input on purpose: it is deterministic and needs no
# network access, so every job computes the same value even when the registry is flaky.
DOCKERFILE="cann_test_version/Dockerfile.base.${OS_TAG}.cann.test"
[ -f "$DOCKERFILE" ] || { echo "missing $DOCKERFILE" >&2; exit 1; }

HASH=$(sha256sum "$DOCKERFILE" | cut -c1-8)

echo "${REGISTRY}:build-base-${OS_TAG}-os${OS_VERSION}-${ARCH}-py${PY_VERSION}-${HASH}${SUFFIX}"
