// To find one byte, search with the standard library. It gives the same answer, but is slower on long text.
//= Some(2)
//= None

fn memchr(needle: u8, haystack: &[u8]) -> Option<usize> {
    haystack.iter().position(|&b| b == needle)
}

fn main() {
    println!("{:?}", memchr(b'l', b"hello"));
    println!("{:?}", memchr(b'z', b"hello"));
}
