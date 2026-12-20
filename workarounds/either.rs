// Write the small enum yourself, with only the parts you use. This one lets a function return one of two iterators.
//= 1
//= 2
//= 3
//= 3
//= 2
//= 1

enum Either<L, R> {
    Left(L),
    Right(R),
}

impl<T, L: Iterator<Item = T>, R: Iterator<Item = T>> Iterator for Either<L, R> {
    type Item = T;
    fn next(&mut self) -> Option<T> {
        match self {
            Either::Left(l) => l.next(),
            Either::Right(r) => r.next(),
        }
    }
}

fn count(up: bool) -> impl Iterator<Item = u32> {
    if up { Either::Left(1..4) } else { Either::Right((1..4).rev()) }
}

fn main() {
    for n in count(true) {
        println!("{n}");
    }
    for n in count(false) {
        println!("{n}");
    }
}
