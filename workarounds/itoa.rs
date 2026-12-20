// The standard library can already turn a number into text. It is slower than itoa, because it makes a new String each time.
//= 1234
//= total: 1234

fn main() {
    let n = 1234u32;
    println!("{}", n.to_string());
    let mut line = String::from("total: ");
    line.push_str(&n.to_string());
    println!("{line}");
}
