mod app;
mod browser;
mod omnibox;
mod reader;
mod shield;
pub mod tabs;
pub mod theme;
pub mod storage;
pub mod vault;
pub mod session;
pub mod splitview;
pub mod spaces;
pub mod keep_awake;
pub mod updater;
pub mod downloads_panel;
pub mod favicon;
pub mod extensions;

mod pip;

pub fn run() {
    app::run();
}
