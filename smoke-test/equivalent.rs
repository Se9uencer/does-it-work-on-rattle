//= true false

use equivalent::Equivalent;

fn main() {
    println!("{} {}", Equivalent::equivalent(&5u8, &5u8), Equivalent::equivalent(&5u8, &6u8));
}
