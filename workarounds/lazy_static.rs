// Use LazyLock from the standard library. It needs no macro.
//= 9

use std::sync::LazyLock;

static SQUARES: LazyLock<Vec<u32>> = LazyLock::new(|| (1..=3).map(|n| n * n).collect());

fn main() {
    println!("{}", SQUARES[2]);
}
