// Encode the text yourself. This keeps letters, digits and - _ . ~ as they are, and writes every other byte as %XX.
//= a%20b%2F%C3%A9

fn encode(text: &str) -> String {
    let mut out = String::new();
    for b in text.bytes() {
        if b.is_ascii_alphanumeric() || b == b'-' || b == b'_' || b == b'.' || b == b'~' {
            out.push(b as char);
        } else {
            out.push_str(&format!("%{b:02X}"));
        }
    }
    out
}

fn main() {
    println!("{}", encode("a b/é"));
}
