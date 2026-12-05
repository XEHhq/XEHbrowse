use crate::browser::BrowserWindow;
use crate::version;
use gtk4::prelude::*;
use gtk4::Application;

pub fn run() {
    if std::env::args().any(|a| a == "--version" || a == "-v") {
        println!("xeHbrowse {}", version::VERSION);
        return;
    }

    let app = Application::builder()
        .application_id("org.xehhq.xeHbrowse")
        .build();

    app.connect_activate(|app| {
        BrowserWindow::new(app);
    });

    app.run();
}
