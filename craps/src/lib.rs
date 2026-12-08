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

// Runtime mode selection belongs to Craps, not the subscription framework.
macro_rules! subscribe_mode {
    ($chain:expr, $slot:ident, $mode:ident, |$e:ident: Option<&mut $t:ty>, $m:ident| $body:block) => {
        dice_rs::subscribe!(
            $chain, slot $slot,
            |$e: Option<&mut $t>, $m| {
                if *$crate::RUNTIME_MODE == $crate::RuntimeMode::$mode {
                    $body
                } else {
                    dice_rs::DiceResult::Ok
                }
            }
        );
    };
}

pub(crate) use subscribe_mode;

pub fn use_craps() {
}
