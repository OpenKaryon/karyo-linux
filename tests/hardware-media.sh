#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Synthetic fixtures only: no diagnostic binary, image, root access or network.
set -eu
umask 022

source_root=$(CDPATH='' cd -P -- "$(dirname -- "$0")/.." && pwd -P)
checker=$source_root/tools/check-hardware-media.sh
scratch=$(mktemp -d "${TMPDIR:-/tmp}/karyo-hardware-media.XXXXXX")
scratch=$(CDPATH='' cd -P -- "$scratch" && pwd -P)
trap 'rm -rf -- "$scratch"' EXIT
trap 'exit 1' HUP INT TERM

root="$scratch/extracted root with spaces"
target=$root/usr/bin/karyo-qa

fail() {
  printf 'hardware-media: %s\n' "$1" >&2
  [ ! -f "$scratch/output" ] || cat "$scratch/output" >&2
  exit 1
}

# Restore a valid 64-byte ELF64 x86_64 header with a nonzero entry point.
# There are no program headers or code, so this fixture is not runnable.
reset() {
  rm -rf -- "$root" "$scratch/outside"
  mkdir -p -- "$root/usr/bin"
  {
    printf '\177ELF\002\001\001\000'
    printf '\000\000\000\000\000\000\000\000'
    printf '\003\000\076\000\001\000\000\000'
    printf '\100'
    head -c 39 /dev/zero
  } > "$target"
  chmod 0755 "$target"
}

# Replace one header byte: patch DECIMAL_OFFSET OCTAL_VALUE
patch() {
  printf "\\$2" | dd of="$target" bs=1 seek="$1" conv=notrunc 2>/dev/null
}

# expect STATUS MESSAGE LABEL [CHECKER_ARGUMENT...]
expect() {
  expected=$1
  message=$2
  label=$3
  shift 3
  status=0
  sh "$checker" "$@" > "$scratch/output" 2>&1 || status=$?
  [ "$status" -eq "$expected" ] || fail "$label: expected status $expected, got $status"
  grep -F -q -- "$message" "$scratch/output" || fail "$label: missing message: $message"
}

accept() {
  expect 0 'file check accepted; not executed' "$1" "$root"
}

refuse() {
  expect 1 "$2" "$1" "$root"
}

reset
accept 'position-independent executable'
patch 7 003
accept 'GNU/Linux ABI value'
reset
patch 16 002
accept 'fixed-address executable'

# The operator's own path may be relative, begin with a dash or be a link.
reset
cd "$scratch"
expect 0 'file check accepted' 'relative path with spaces' 'extracted root with spaces'
ln -s -- 'extracted root with spaces' '-linked root'
expect 0 'file check accepted' 'linked root with a leading dash' '-linked root'
cd "$source_root"

expect 2 'exactly one directory' 'no argument'
expect 2 'exactly one directory' 'two arguments' "$root" "$root"
expect 2 'must not be empty' 'empty argument' ''
expect 2 'not a directory' 'missing root' "$scratch/absent"
expect 2 'not a directory' 'file as root' "$target"
expect 2 'not the running system' 'running system root' /

rm -- "$target"
refuse 'missing target' 'is missing'
mkdir -- "$target"
refuse 'directory target' 'is not a regular file'
rmdir -- "$target"
mkfifo -- "$target"
refuse 'FIFO target' 'is not a regular file'
rm -rf -- "$root/usr"
refuse 'missing ancestor' 'usr is missing'

# Every redirected path leads to an otherwise valid file.
reset
mv -- "$root/usr" "$root/real usr"
ln -s 'real usr' "$root/usr"
refuse 'symlinked usr' 'usr is a symbolic link'

reset
mv -- "$root/usr/bin" "$root/usr/real bin"
ln -s 'real bin' "$root/usr/bin"
refuse 'symlinked usr/bin' 'usr/bin is a symbolic link'

reset
mkdir -- "$scratch/outside"
mv -- "$root/usr/bin" "$scratch/outside/bin"
ln -s "$scratch/outside/bin" "$root/usr/bin"
refuse 'usr/bin linked outside the root' 'usr/bin is a symbolic link'

reset
mv -- "$target" "$root/usr/bin/real karyo-qa"
ln -s 'real karyo-qa' "$target"
refuse 'symlinked target' 'usr/bin/karyo-qa is a symbolic link'
rm -- "$root/usr/bin/real karyo-qa"
refuse 'dangling target link' 'usr/bin/karyo-qa is a symbolic link'

reset
chmod 0775 "$target"
refuse 'group-writable target' 'writable by group or others'
chmod 0757 "$target"
refuse 'world-writable target' 'writable by group or others'
chmod 0644 "$target"
refuse 'non-executable target' 'not executable by all users'
chmod 0744 "$target"
refuse 'owner-only executable target' 'not executable by all users'
chmod 4755 "$target"
refuse 'set-user-ID target' 'set-user-ID or set-group-ID'

# Refusal cases name the byte offset and its replacement octal value.
while read -r offset value message; do
  reset
  patch "$offset" "$value"
  refuse "header byte $offset" "$message"
done <<'EOF'
0 000 not an ELF file
4 001 not ELF64
5 002 not little-endian
6 000 unknown ELF version
7 011 Linux-compatible ELF ABI
16 001 not an executable ELF type
18 267 not for x86_64
24 000 no ELF entry point
EOF

reset
printf '\177ELF\002\001\001' > "$target"
refuse 'truncated header' 'truncated ELF64 header'
: > "$target"
refuse 'empty target' 'not an ELF file'

# A runnable script would leave a marker if the checker executed it.
printf '#!/bin/sh\n: > "%s/executed"\n' "$scratch" > "$target"
refuse 'script target' 'not an ELF file'
[ ! -e "$scratch/executed" ] || fail 'the checker executed its target'

printf 'hardware-media: synthetic fixtures ok\n'
