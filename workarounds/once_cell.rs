// Use OnceLock from the standard library. It also sets a value up once and then shares it.
//= set up once
//= 3
//= 3

use std::sync::OnceLock;

static WORDS: OnceLock<Vec<u32>> = OnceLock::new();

fn words() -> &'static Vec<u32> {
    WORDS.get_or_init(|| {
        println!("set up once");
        vec![1, 2, 3]
    })
}

fn main() {
    println!("{}", words().len());
    println!("{}", words()[2]);
}
