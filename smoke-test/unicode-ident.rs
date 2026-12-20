//= true false

fn main() {
    println!("{} {}", unicode_ident::is_xid_start('a'), unicode_ident::is_xid_start('1'));
}
