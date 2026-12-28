#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Inspect the optional hardware diagnostic in an extracted root filesystem.
# Reads metadata and one ELF header; never executes or changes target files.
# Exit status: 0 accepted, 1 refused, 2 unusable arguments.
set -eu
LC_ALL=C
export LC_ALL

target=usr/bin/karyo-qa

usage() {
  printf 'check-hardware-media: %s\n' "$1" >&2
  printf 'Usage: sh tools/check-hardware-media.sh EXTRACTED_ROOTFS\n' >&2
  exit 2
}

refuse() {
  printf 'check-hardware-media: refused: %s\n' "$1" >&2
  exit 1
}

# Print an inclusive range of hexadecimal digits; byte N starts at digit 2N+1.
digits() {
  printf '%s\n' "$header" | cut -c "$1"
}

[ "$#" -eq 1 ] || usage 'expected exactly one directory'
[ -n "$1" ] || usage 'the directory must not be empty'
# An explicit prefix keeps cd from interpreting "-", options or CDPATH.
case $1 in
  /*) root=$1 ;;
  *) root=./$1 ;;
esac
[ -d "$root" ] || usage 'the argument is not a directory'
cd -P "$root" || usage 'the directory cannot be entered'
case $(pwd -P) in
  / | //) usage 'supply an extracted rootfs, not the running system' ;;
esac

# All remaining paths are relative to the root. Check each component before
# looking below it, so an absolute or relative link cannot redirect the check.
for directory in usr usr/bin; do
  [ ! -L "$directory" ] || refuse "$directory is a symbolic link"
  [ -d "$directory" ] || refuse "$directory is missing or is not a directory"
done
[ ! -L "$target" ] || refuse "$target is a symbolic link"
[ -e "$target" ] || refuse "$target is missing"
[ -f "$target" ] || refuse "$target is not a regular file"

mode=$(stat -c %a "$target") || refuse "$target mode cannot be read"
[ "$((0$mode & 0022))" -eq 0 ] || refuse "$target is writable by group or others"
[ "$((0$mode & 0111))" -eq "$((0111))" ] || refuse "$target is not executable by all users"
[ "$((0$mode & 06000))" -eq 0 ] || refuse "$target has set-user-ID or set-group-ID mode"

[ -r "$target" ] || refuse "$target cannot be read by the current user"
header=$(od -An -v -tx1 -N64 "$target" | tr -d ' \n')
[ "$(digits 1-8)" = 7f454c46 ] || refuse "$target is not an ELF file"
[ "${#header}" -eq 128 ] || refuse "$target has a truncated ELF64 header"
[ "$(digits 9-10)" = 02 ] || refuse "$target is not ELF64"
[ "$(digits 11-12)" = 01 ] || refuse "$target is not little-endian"
[ "$(digits 13-14)" = 01 ] || refuse "$target has an unknown ELF version"
# Linux executables ordinarily use the System V (0) or GNU/Linux (3) ABI value.
case $(digits 15-16) in
  00 | 03) ;;
  *) refuse "$target does not use a Linux-compatible ELF ABI" ;;
esac
# ET_EXEC and ET_DYN cover fixed-address and position-independent executables.
case $(digits 33-36) in
  0200 | 0300) ;;
  *) refuse "$target is not an executable ELF type" ;;
esac
[ "$(digits 37-40)" = 3e00 ] || refuse "$target is not for x86_64"
[ "$(digits 49-64)" != 0000000000000000 ] || refuse "$target has no ELF entry point"

printf '%s: file check accepted; not executed, no hardware tested\n' "$target"
