# Does it work on Rattle?

**I tried the 100 most downloaded Rust libraries on [Rattle](https://github.com/anthropics/rattle), Anthropic's new Rust-like language. 11 work today.**

Open [`index.html`](index.html) to search the full table. It shows what stops each library that doesn't work, and for problems in a library's own code, the exact line.

| Result | Libraries |
|---|---:|
| Works | 11 |
| Its own code doesn't compile | 41 |
| Needs another library that doesn't compile | 40 |
| Windows only, so nothing to test on Linux | 8 |

The 11 that work: `bitflags`, `cfg-if`, `equivalent`, `fastrand`, `rustc-hash`, `ryu`, `scopeguard`, `semver`, `strsim`, `toml_datetime` and `unicode-ident`.

Tested on 19 December 2026 with Rattle commit `3237c14`. Rattle is a research preview and changes quickly, so newer versions may do better.

## What stops the rest

- **Unsized types** stop 10 libraries. These are text, lists and trait objects used directly as types.
- **Unions** stop 5, and so do **missing parts of the standard library**.
- **`libc`** holds back the most other libraries: 7 of the 100.
- Well-known libraries are often blocked by a small one. `tokio` needs `pin-project-lite`, and `serde` needs `serde_core`.

## What the results mean

- **Works** means it compiled and gave the right answers in one small test program. That is not a full test.
- **No proofs were checked.** Proving a library is a separate, harder step.
- **Only the first problem is shown.** Fixing it may reveal more.
- **A blocked library's own code was never reached,** so it may have problems of its own.
- Each library was compiled with its default features for x86-64 Linux. Build scripts weren't run, because Rattle has none.
- `aws-lc-sys`, a large C library that `rustls` needs, wasn't tried.

These are limits of Rattle today, not faults in the libraries.

## Run it yourself

You need Python 3.11 or newer, Docker that can run x86-64 Linux programs with AVX2, about 5 GB of free disk space, and Docker's memory limit set to 14 GB or more. I ran it on an Apple M3 Max, where Docker uses Rosetta.

1. Download the Rattle toolchain (about 1 GB) and unpack it. This is an unofficial build by [rattleup](https://github.com/mikamika06/rattleup).

   ```sh
   curl -LO https://github.com/mikamika06/rattleup/releases/download/rattle-3237c1496/rattle-x86_64-linux.tar.gz
   echo "fd8940895869c128ae6f43b01366ef292168f139a247633582601b729179fcca  rattle-x86_64-linux.tar.gz" | shasum -a 256 -c
   tar xzf rattle-x86_64-linux.tar.gz
   export RATTLE="$PWD/rattle-x86_64-linux"
   ```

2. In this folder, run:

   ```sh
   python3 fetch.py        # downloads the same library versions from crates.io
   python3 table.py        # compiles everything and writes table.json
   python3 page.py         # writes index.html
   python3 smoke_test.py   # runs the 11 that work
   ```

Rattle runs inside Docker with no network access. `table.py` first checks itself on nine tiny libraries with known answers, and stops if any result is wrong.

To test today's top 100 instead, run `python3 pick_top.py 100`, delete `extra.json`, run `python3 fetch_deps.py`, and then run the steps above from `table.py`. `page.py` and `smoke_test.py` have the date, the Rattle version and the 11 libraries written in, so update those too.

## Files

| File | What it does |
|---|---|
| `table.json` | Every result, with Rattle's full error messages |
| `crates.json`, `extra.json` | The exact versions and checksums of the 100 libraries and 58 helpers |
| `resolve.py` | Works out dependencies and features, like a small Cargo |
| `box.py` | Runs Rattle inside Docker |

## Related

[rust-on-rattle](https://github.com/vibed-and-tested/rust-on-rattle) goes further on 20 small libraries, and checks proofs too. [rust2rattle](https://github.com/cykaan/rust2rattle) helps get a Rust project ready for Rattle.

Unofficial, and not affiliated with Anthropic or any of these libraries. Built with Claude.

[MIT license](LICENSE). It doesn't cover the lines of library code quoted in the results, which belong to their authors.
