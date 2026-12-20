# How to contribute

You can do the first two in your browser, without installing Rattle. When you open a pull request, GitHub runs the test and shows what changed.

**Results are never typed in by hand.** Every result comes from a real run, so please don't edit `table.json` to change one.

## Add a workaround

Add a file called `workarounds/NAME.rs`, where NAME is a library in the table. It is a small program that does the library's job without it:

```rust
// The standard library can already turn a number into text.
//= 1234

fn main() {
    println!("{}", 1234u32.to_string());
}
```

- Start with `// ` lines that explain the workaround in plain words. Say what it can't do, or if it is slower.
- Each `//= ` line is a line the program should print.
- The test compiles and runs it with Rattle. It must print exactly those lines.
- Write the code yourself, or only copy code whose license allows it.

A workaround helps people who use the library in their own code. It doesn't fix other libraries that depend on it.

## Add a library

Add a line to `more-libraries.txt` with the name and the exact version on crates.io, such as `hex 0.4.3`. Or [ask for it](https://github.com/Se9uencer/does-it-work-on-rattle/issues/new/choose), and someone can add it for you.

If it compiles, add a test program as `smoke-test/NAME.rs`. It looks like a workaround, but uses the library and needs no explanation. Without one, the table says "Compiles, not run".

## Move to a new Rattle build

1. Put the new tag, commit, address and SHA-256 in `rattle-version.json`.
2. Open a pull request. Its test summary lists every result that changed.
3. To save the new results, download `github-pages` from that test run and commit its `table.json`.

## Run the test yourself

See [Run it yourself](README.md#run-it-yourself).
