mod app;
mod browser;
pub mod downloads_panel;
pub mod extensions;
pub mod favicon;
pub mod keep_awake;
mod omnibox;
mod reader;
pub mod session;
mod shield;
pub mod spaces;
pub mod splitview;
pub mod storage;
pub mod tabs;
pub mod theme;
pub mod updater;
pub mod vault;

mod pip;

pub fn run() {
    app::run();
}
