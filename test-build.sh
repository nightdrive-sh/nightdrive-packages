#!/bin/bash
# Builds every package in build-order.txt in a clean Fedora container, as COPR would: each line against the RPMs of
# the lines above (a local repo) and Fedora, a line's packages side by side. For checking a spec change before pushing it.
#   ./test-build.sh [PACKAGE...]   only these (their dependencies must have been built before, in out/)
#   FEDORA=45 ./test-build.sh      only that Fedora (by default each one the COPR builds for)
#   ARCH=x86_64 ./test-build.sh    another architecture, emulated (slow; needs qemu-user-static)
#   JOBS=6 ./test-build.sh         at most so many cores
# Needs Podman. The RPMs (repo/) and logs of each Fedora go to out/fedora-VERSION-ARCH/ (git-ignored).
set -euo pipefail
cd "$(dirname "$0")"
FEDORA=${FEDORA:-44 45}
ARCH=${ARCH:-$(uname -m)}
JOBS=${JOBS:-$(nproc)}

build() {   # FEDORA PACKAGE...
  local fedora=$1 out="$PWD/out/fedora-$1-$ARCH"; shift
  mkdir -p "$out"
  echo "Fedora $fedora $ARCH"
  podman run --rm --platform "linux/$ARCH" --cpus "$JOBS" -v "$PWD":/src:ro,Z -v "$out":/out:Z \
    "registry.fedoraproject.org/fedora:$fedora" bash -c '
set -uo pipefail
fedora=$1 jobs=$2 only=" ${*:3} "
dnf -y -q install make rpmdevtools rpm-build dnf-plugins-core createrepo_c >/dev/null 2>&1
printf "[local]\nname=local\nbaseurl=file:///out/repo\ngpgcheck=0\nskip_if_unavailable=1\n" > /etc/yum.repos.d/local.repo
mkdir -p /out/repo; createrepo_c -q /out/repo
cd /src; failed=0
one() {
    local p=$1 log=/out/$1.log o=/tmp/srpm/$1 start=$SECONDS; mkdir -p "$o"
    if make -s -f .copr/Makefile srpm outdir="$o" spec="$p/$p.spec" >"$log" 2>&1 \
       && dnf -y builddep --refresh "$o"/*.src.rpm >>"$log" 2>&1 \
       && rpmbuild --rebuild --define "_rpmdir /out/repo" --define "_smp_build_ncpus $jobs" "$o"/*.src.rpm >>"$log" 2>&1; then
      echo "ok     $p ($((SECONDS - start)) s)"
    else
      echo "FAILED $p ($p.log)"; return 1
    fi
}
while read -r line; do
  pids=()
  for p in $line; do
    if [[ $p == *"<"* ]]; then (( fedora < ${p#*<} )) || continue; p=${p%<*}; fi
    [[ $only == "  " || $only == *" $p "* ]] || continue
    one "$p" & pids+=($!)
  done
  for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
  createrepo_c -q --update /out/repo
done < <(grep -vE "^\s*(#|$)" build-order.txt)
exit $failed' build "$fedora" "$JOBS" "$@"
}

failed=0
for f in $FEDORA; do build "$f" "$@" || failed=1; done
exit $failed
