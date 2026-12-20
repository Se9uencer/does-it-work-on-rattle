use core::hash::{BuildHasher, Hasher};
bitflags::bitflags! { #[derive(Clone, Copy, PartialEq)] pub struct F: u8 { const A = 1; const B = 2; } }
cfg_if::cfg_if! { if #[cfg(target_os = "linux")] { fn os() -> u8 { 1 } } else { fn os() -> u8 { 0 } } }
fn main() {
    println!("bitflags {}", (F::A | F::B).bits());
    println!("cfg-if {}", os());
    println!("unicode-ident {} {}", unicode_ident::is_xid_start('a'), unicode_ident::is_xid_start('1'));
    let mut b = ryu::Buffer::new();
    println!("ryu {}", b.format(1.234f64));
    println!("strsim {}", strsim::levenshtein("kitten", "sitting"));
    println!("semver {}", semver::Version::parse("1.2.3-rc.1").unwrap() < semver::Version::parse("1.2.3").unwrap());
    { let _g = scopeguard::guard(7u8, |x: u8| println!("scopeguard {}", x)); }
    let mut r = fastrand::Rng::with_seed(1);
    let n = r.u32(10..20);
    println!("fastrand {}", n >= 10 && n < 20);
    println!("equivalent {}", equivalent::Equivalent::equivalent(&5u8, &5u8));
    let d: toml_datetime::Datetime = "2026-12-19".parse().unwrap();
    println!("toml_datetime {}", d.date.unwrap().day);
    let h = |x: u64| { let mut s = rustc_hash::FxBuildHasher.build_hasher(); s.write_u64(x); s.finish() };
    println!("rustc-hash {}", h(1) == h(1) && h(1) != h(2));
}
