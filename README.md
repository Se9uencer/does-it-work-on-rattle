# Does it work on Rattle?

**I tried the 100 most downloaded Rust libraries on [Rattle](https://github.com/anthropics/rattle), Anthropic's new Rust-like language. 11 work today.**

**[Search the full table](https://se9uencer.github.io/does-it-work-on-rattle/).** It shows what stops each library that doesn't work, and for problems in a library's own code, the exact line. Some libraries also have a tested workaround.

**You can add to it.** [Suggest a workaround or a library](CONTRIBUTING.md), and GitHub tests it with Rattle automatically.

| Result | Libraries |
|---|---:|
| Works | 11 |
| Its own code doesn't compile | 41 |
| Needs another library that doesn't compile | 40 |
| Windows only, so nothing to test on Linux | 8 |

The 11 that work: `bitflags`, `cfg-if`, `equivalent`, `fastrand`, `rustc-hash`, `ryu`, `scopeguard`, `semver`, `strsim`, `toml_datetime` and `unicode-ident`.

These are the results from 19 December 2026, with Rattle commit `3237c14`. Rattle is a research preview and changes quickly, so the online table may be newer.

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

In this folder, run:

```sh
python3 get_rattle.py     # downloads Rattle (1.2 GB) and checks it
python3 fetch.py          # downloads the same library versions from crates.io
python3 table.py          # compiles everything and writes table.json
python3 run_examples.py   # runs the test programs and workarounds
python3 page.py           # writes index.html
```

The Rattle build is an unofficial one, by [rattleup](https://github.com/mikamika06/rattleup). It runs inside Docker with no network access. `table.py` first checks itself on nine tiny libraries with known answers, and stops if any result is wrong.

To test today's top 100 instead, run `python3 pick_top.py 100`, delete `extra.json`, and then run the steps above from `fetch.py`.

## Files

| File | What it does |
|---|---|
| `table.json` | Every result, with Rattle's full error messages |
| `crates.json`, `extra.json` | The exact versions and checksums of the 100 libraries and their helpers |
| `more-libraries.txt` | Libraries people asked for |
| `workarounds/` | Tested programs that do a library's job without it |
| `smoke-test/` | A small test program for each library that works |
| `rattle-version.json` | Which Rattle build is tested |
| `resolve.py` | Works out dependencies and features, like a small Cargo |
| `box.py` | Runs Rattle inside Docker |

## Related

[rust-on-rattle](https://github.com/vibed-and-tested/rust-on-rattle) goes further on 20 small libraries, and checks proofs too. [rust2rattle](https://github.com/cykaan/rust2rattle) helps get a Rust project ready for Rattle.

Unofficial, and not affiliated with Anthropic or any of these libraries. Built with Claude.

[MIT license](LICENSE). It doesn't cover the lines of library code quoted in the results, which belong to their authors.
