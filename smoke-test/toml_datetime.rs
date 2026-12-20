//= 2026 12 19

fn main() {
    let d: toml_datetime::Datetime = "2026-12-19".parse().unwrap();
    let date = d.date.unwrap();
    println!("{} {} {}", date.year, date.month, date.day);
}
