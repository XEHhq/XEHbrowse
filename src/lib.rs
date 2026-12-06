#![allow(dead_code)]

pub mod app;
mod browser;
mod downloads_panel;
mod extensions;
mod favicon;
mod keep_awake;
mod omnibox;
mod pip;
pub mod reader;
mod session;
pub mod spaces;
pub mod splitview;
pub mod storage;
mod tabs;
pub mod theme;
pub mod updater;
pub mod vault;
pub mod version;

pub fn run() {
    app::run();
}
