//= true

use semver::Version;

fn main() {
    println!("{}", Version::parse("1.2.3-rc.1").unwrap() < Version::parse("1.2.3").unwrap());
}
