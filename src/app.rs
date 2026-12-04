use crate::browser::BrowserWindow;
use crate::version;
use glib::Bytes;
use gtk::Application;
use std::process::exit;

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
