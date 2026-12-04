mod record;
mod recorder;
mod replayer;

use lazy_static::lazy_static;

#[derive(PartialEq)]
enum RuntimeMode {
    Record,
    Replay,
}

lazy_static! {
    pub(crate) static ref RUNTIME_MODE: RuntimeMode = {
        match std::env::var("RUNTIME_MODE").as_deref() {
            Ok("RECORD") => RuntimeMode::Record,
            Ok("REPLAY") => RuntimeMode::Replay,
            _ => panic!("RUNTIME_MODE must be either RECORD or REPLAY"),
        }
    };
}

pub fn use_craps() {
}
