# Boot palette shadow

A stand-alone Rust model of the decisions in `boot/boot_palette_sync.py`. It is
a pilot: nothing installs, packages, starts or calls it. The Python follower
remains the only implementation that acts on a system.

The crate is pure computation over typed values. It needs only the standard
library, has no binary, reads no file and starts no process.

## What it answers

- `Policy::from_text` reads `KARYO_BOOT_APPEARANCE` as automatic or disabled.
  Text that cannot be read is an error, not an opt-out.
- `Appearance` turns the owner's light, dark or auto choice, the accent and the
  local hour into one of the twelve packaged palettes.
- `plan` takes an operation (sync, factory or confirm) and a `Snapshot` of an
  installed or live system. It leaves the machine alone, refuses with an error,
  or returns a due change with its ordered steps.
- `simulate` walks those steps over the snapshot, fails one of them on request
  and returns what the next run would find.

`parity_cases.txt` describes the same behaviour as short named cases and traces
of successive runs. It is the quickest way to read the policy, including
protected administrator choices, interrupted changes and the limit of three
attempts.

## Parity criteria

`src/tests.rs` runs the table through the Rust model. `test_parity.py` runs it
through the existing Python functions, with every seam to the machine mocked.
The model matches only while both suites pass at one source revision:

- the packaged palettes have the same names and order;
- each appearance gives the same palette, including the hours around 07:00 and
  19:00 and missing or unknown Home values;
- each policy text is automatic, disabled or the same error;
- each run ends in the same success or error with the same wording, attempts
  the same effects in the same order, and leaves the same marker, theme and
  record;
- a run without a due change attempts no effect, and the timer's first check
  without locks agrees with it;
- each later run of a trace starts from the marker, theme and record that the
  previous run really left, not from a copy in the table.

The Rust suite also combines a few values of every field with each operation and
each single failure. That checks the model against its own safety rules. It is
not a comparison with Python.

Change the policy in Python first, then the table, then the model.

## Limitations

- Agreement on synthetic cases says nothing about a real boot, initramfs,
  package or image. Replacing any Python code needs its own decision, review and
  native acceptance.
- File access and ownership checks, JSON and Home settings, kernel arguments,
  the owner account and its processes, Plymouth, initramfs contents, locks and
  publication stay in Python. The model takes their results as given.
- A `Snapshot` holds every value at once, while Python reads them one by one. An
  integration must keep that order. In particular, it must not start the Home
  settings reader before the policy, marker and administrator checks pass.
- A plan is valid only for the values it was made from. The second check under
  the package locks is not modelled; a caller would have to plan again there.
- A simulated step fails without any effect, and only one step fails per run.
  Real tools can fail after they have already changed something.
- The caller supplies the local hour. Exit codes and output streams are not
  modelled; `ok` and `error` in the table correspond to exit status 0 and 1.

## Parity observations

The Python follower has two surprising properties. The model reproduces them on
purpose, and a trace in the table records each one. Changing them is a separate
decision about the Python program.

- Two interruptions lose track of a palette. A run stops after it selected a
  palette but before it adopted it. The owner then chooses another palette, and
  the next run stops before its selection. From then on the first palette counts
  as an administrator's choice. The follower preserves it and no longer follows
  the owner, even if the owner chooses that palette again.
- A repeated `factory` can succeed without its palette. After three failed
  attempts the next call reports success but selects nothing, and `confirm` then
  accepts the theme that was adopted before. The present image hook stops at the
  first failed call, so only a caller that repeats it gets this far.

## Checks

Use an isolated Debian 13 system with its packaged `rustc` 1.85 and Python. This
file records no result. Run from the repository root and keep build output
outside the source tree:

```sh
out=$(mktemp -d)
rustc --edition=2021 --test boot/rust/palette/src/lib.rs -o "$out/palette_tests"
"$out/palette_tests"
python3 -B -m unittest discover -s boot/rust/palette
```

Cargo writes a lock file and a target directory beside the manifest, so give it
a copy:

```sh
cp -r boot/rust/palette "$out/crate"
cargo test --offline --manifest-path "$out/crate/Cargo.toml"
```
