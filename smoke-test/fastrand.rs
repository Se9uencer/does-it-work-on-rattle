//= true

fn main() {
    let mut rng = fastrand::Rng::with_seed(1);
    let n = rng.u32(10..20);
    println!("{}", n >= 10 && n < 20);
}
