//= 1.234

fn main() {
    let mut buffer = ryu::Buffer::new();
    println!("{}", buffer.format(1.234f64));
}
