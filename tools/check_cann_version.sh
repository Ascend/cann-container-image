#!/usr/bin/env bash
# Answer one question: given a CANN version string, can we build images from it, and with which chips?
#
#   ./tools/check_cann_version.sh 9.3.0-20261225043006
#   ./tools/check_cann_version.sh "CANN 9.3.0-20261225043006"
#   ./tools/check_cann_version.sh --scan [N]   # last N versions in the bucket (default 20)
#
# Exit codes: 0 = every pipeline chip is published on both arches,
#             3 = buildable but some pipeline chips are missing (use the printed chips= value),
#             1 = bad input / version not published / listing failed.
set -u

OBS_HOST="https://ascend-cann-open.obs.cn-north-4.myhuaweicloud.com"
PIPELINE_CHIPS="a3 910b 950 310p"

usage() {
  echo "usage: $0 <cann_version>      e.g. $0 9.3.0-20261225043006" >&2
  echo "       $0 --scan [N]         check the last N versions (default 20)" >&2
  exit 1
}

# Prints the ops chips published for <version> on <arch>, one per line.
chips_of() {
  listing=$(curl -fsSL --retry 3 --connect-timeout 30 --max-time 60 \
    "${OBS_HOST}/?prefix=CANN_BVERSION/CANN%20$1/run/$2/&max-keys=1000") || return 1
  printf '%s' "${listing}" \
    | grep -oE 'Ascend-cann-[A-Za-z0-9]+-ops_[^<]+\.run' \
    | sed -E 's/^Ascend-cann-([A-Za-z0-9]+)-ops_.*/\1/' \
    | tr 'A-Z' 'a-z' | sort -u || true
}

# ops chips present on both arches (empty when a listing fails)
chips_both_arches() {
  acc=""
  seen=0
  for arch in x86_64-linux aarch64-linux; do
    cur=$(chips_of "$1" "${arch}") || return 1
    seen=$((seen + 1))
    if [ "${seen}" -eq 1 ]; then
      acc="${cur}"
      continue
    fi
    keep=""
    for c in ${acc}; do
      printf '%s\n' "${cur}" | grep -qx "${c}" && keep="${keep}${keep:+ }${c}"
    done
    acc="${keep}"
  done
  printf '%s' "${acc}"
}

if [ "${1:-}" = "--scan" ]; then
  LIMIT="${2:-20}"
  listing=$(curl -fsSL --retry 3 --connect-timeout 30 --max-time 60 \
    "${OBS_HOST}/?prefix=CANN_BVERSION/&delimiter=/&max-keys=1000") || {
    echo "ERROR: cannot list CANN versions" >&2
    exit 1
  }
  VERS=$(printf '%s' "${listing}" \
    | grep -oE '<Prefix>CANN_BVERSION/CANN [^<]+/</Prefix>' \
    | sed -E 's#^.*CANN (.*)/</Prefix>$#\1#' \
    | grep -E '^[0-9]+\.[0-9]+\.[0-9]+([._-][0-9A-Za-z]+)?$' \
    | awk -F'[-_.]' '{print $(NF)"\t"$0}' | sort -n | tail -"${LIMIT}" | cut -f2)
  printf '%-26s %s\n' "version" "missing pipeline chips"
  printf '%-26s %s\n' "-------" "----------------------"
  bad=0
  total=0
  for v in ${VERS}; do
    total=$((total + 1))
    both=$(chips_both_arches "${v}") || { printf '%-26s %s\n' "${v}" "LIST FAILED"; continue; }
    missing=""
    for c in ${PIPELINE_CHIPS}; do
      printf '%s\n' ${both} | grep -qx "${c}" || missing="${missing}${missing:+ }${c}"
    done
    if [ -n "${missing}" ]; then
      bad=$((bad + 1))
      printf '%-26s %s\n' "${v}" "${missing}"
    fi
  done
  echo
  echo "checked ${total} versions, ${bad} incomplete"
  exit $([ "${bad}" -eq 0 ] && echo 0 || echo 3)
fi

[ $# -ge 1 ] || usage

VERSION=$(printf '%s' "$1" | sed -E 's/^[[:space:]]*CANN[[:space:]]+//; s/^[[:space:]]+//; s/[[:space:]]+$//')
if ! printf '%s' "${VERSION}" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+(\.[0-9A-Za-z]+)?([-_][0-9A-Za-z]+)?$'; then
  echo "ERROR: not a CANN version: '$1'" >&2
  exit 1
fi

# Prints "<file> <size_bytes>" for every object under .../run/<arch>/
list_arch() {
  listing=$(curl -fsSL --retry 3 --connect-timeout 30 --max-time 60 \
    "${OBS_HOST}/?prefix=CANN_BVERSION/CANN%20${VERSION}/run/$1/&max-keys=1000") || return 1
  printf '%s' "${listing}" \
    | grep -oE '<Key>[^<]*</Key>|<Size>[0-9]+</Size>' \
    | sed -E 's#</?(Key|Size)>##g' \
    | paste -d'|' - - \
    | awk -F'|' '{n=$1; sub(/.*\//,"",n); print n, $2}'
}

mb() { awk -v b="$1" 'BEGIN{printf "%.0f MB", b/1048576}'; }

printf 'CANN version: %s\n\n' "${VERSION}"
printf '%-14s %-12s %-12s %s\n' "arch" "toolkit" "nnal" "ops chips"
printf '%-14s %-12s %-12s %s\n' "----" "-------" "----" "---------"

CHIPS_BOTH=""
first=1
for arch in x86_64-linux aarch64-linux; do
  if ! out=$(list_arch "${arch}"); then
    echo "ERROR: cannot list ${OBS_HOST}/?prefix=CANN_BVERSION/CANN ${VERSION}/run/${arch}/" >&2
    exit 1
  fi
  tk=$(printf '%s\n' "${out}" | awk '$1 ~ /^Ascend-cann-toolkit_/ {print $2; exit}')
  nl=$(printf '%s\n' "${out}" | awk '$1 ~ /^Ascend-cann-nnal_/ {print $2; exit}')
  chips=$(printf '%s\n' "${out}" \
    | awk '$1 ~ /^Ascend-cann-[A-Za-z0-9]+-ops_/ {n=$1; sub(/^Ascend-cann-/,"",n); sub(/-ops_.*/,"",n); print n}' \
    | tr 'A-Z' 'a-z' | sort -u)
  if [ -z "${tk}" ] && [ -z "${nl}" ] && [ -z "${chips}" ]; then
    echo "ERROR: nothing is published under CANN_BVERSION/CANN ${VERSION}/run/${arch}/" >&2
    echo "       (version string typo, or this build has not been released yet)" >&2
    exit 1
  fi
  printf '%-14s %-12s %-12s %s\n' "${arch}" \
    "$([ -n "${tk}" ] && mb "${tk}" || echo '-')" \
    "$([ -n "${nl}" ] && mb "${nl}" || echo '-')" \
    "$(printf '%s' "${chips}" | tr '\n' ' ')"
  if [ "${first}" = "1" ]; then
    CHIPS_BOTH="${chips}"
    first=0
  else
    KEEP=""
    for c in ${CHIPS_BOTH}; do
      printf '%s\n' "${chips}" | grep -qx "${c}" && KEEP="${KEEP}${KEEP:+ }${c}"
    done
    CHIPS_BOTH="${KEEP}"
  fi
done

if [ -z "${CHIPS_BOTH}" ]; then
  echo
  echo "verdict: UNUSABLE — no ops package exists on both arches for ${VERSION}"
  exit 1
fi

MISSING=""
AVAILABLE=""
for c in ${PIPELINE_CHIPS}; do
  if printf '%s\n' ${CHIPS_BOTH} | grep -qx "${c}"; then
    AVAILABLE="${AVAILABLE}${AVAILABLE:+,}${c}"
  else
    MISSING="${MISSING}${MISSING:+ }${c}"
  fi
done

echo
echo "ops present on both arches: $(printf '%s' "${CHIPS_BOTH}" | tr '\n' ' ')"
if [ -z "${MISSING}" ]; then
  echo "verdict: OK — every pipeline chip is published; chips=${AVAILABLE}"
  exit 0
fi
echo "verdict: MISSING:${MISSING}"
echo "         build the available ones with: chips=${AVAILABLE}"
exit 3
