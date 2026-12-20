//= linux

cfg_if::cfg_if! {
    if #[cfg(target_os = "linux")] {
        fn system() -> &'static str { "linux" }
    } else {
        fn system() -> &'static str { "other" }
    }
}

fn main() {
    println!("{}", system());
}
