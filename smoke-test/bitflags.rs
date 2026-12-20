//= 3

bitflags::bitflags! {
    #[derive(Clone, Copy, PartialEq)]
    pub struct Flags: u8 {
        const A = 1;
        const B = 2;
    }
}

fn main() {
    println!("{}", (Flags::A | Flags::B).bits());
}
