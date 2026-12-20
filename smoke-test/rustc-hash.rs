//= true true

use core::hash::{BuildHasher, Hasher};

fn hash(x: u64) -> u64 {
    let mut h = rustc_hash::FxBuildHasher.build_hasher();
    h.write_u64(x);
    h.finish()
}

fn main() {
    println!("{} {}", hash(1) == hash(1), hash(1) != hash(2));
}
