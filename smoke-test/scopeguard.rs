//= first
//= then 7

fn main() {
    let _guard = scopeguard::guard(7u8, |x: u8| println!("then {}", x));
    println!("first");
}
