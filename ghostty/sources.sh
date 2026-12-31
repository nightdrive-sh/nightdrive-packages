#!/bin/bash
# Makes Ghostty's Source3: its Zig dependencies, fetched with the Zig it needs (PACKAGING.md), so that the RPM build
# runs offline. Run by .copr/Makefile after spectool has downloaded the other sources into OUTDIR.
#   ghostty/sources.sh SPEC OUTDIR
set -euo pipefail
spec=$1 out=$2
version=$(rpmspec -q --srpm --qf '%{version}' "$spec")
zigv=$(sed -n 's/^%global zig_version //p' "$spec")
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
tar -xzf "$out/ghostty-$version.tar.gz" -C "$tmp"
# COPR makes the SRPM on whatever builder is free, a ppc64le one too, though the package is built only for the Sources'
# architectures: there Zig's own release is downloaded here. ziglang.org's name for the architecture isn't always uname's.
arch=$(uname -m)
[[ $arch != ppc64le ]] || arch=powerpc64le
zig=zig-$arch-linux-$zigv
archive=$out/$zig.tar.xz
if [[ ! -f $archive ]]; then
  # verify-sources.sh checks only the spec's Sources, so this one is checked here, before anything in it runs
  sums=$(dirname "$spec")/sources.sha256
  want=$(awk -v f="$zig.tar.xz" '$1 !~ /^#/ && $2 == f {print $1}' "$sums")
  if [[ -z $want ]]; then
    echo "ghostty/sources.sh: no Zig for this builder ($(uname -m)): $zig.tar.xz isn't in $sums" >&2
    exit 1
  fi
  command -v curl >/dev/null || dnf -y install curl     # the SRPM step's chroot has only what the Makefile installed
  archive=$tmp/$zig.tar.xz
  curl -fsSL --retry 3 -o "$archive" "https://ziglang.org/download/$zigv/$zig.tar.xz"
  sum=$(sha256sum "$archive" | cut -d' ' -f1)
  if [[ $sum != "$want" ]]; then
    echo "ghostty/sources.sh: $zig.tar.xz: sha256 $sum, expected $want" >&2
    exit 1
  fi
fi
tar -xf "$archive" -C "$tmp"
PATH="$tmp/$zig:$PATH" ZIG_GLOBAL_CACHE_DIR="$tmp/cache" "$tmp/ghostty-$version/nix/build-support/fetch-zig-cache.sh"
tar -czf "$out/ghostty-$version-deps.tar.gz" -C "$tmp/cache" p
