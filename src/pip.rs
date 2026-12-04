use crate::browser::BrowserWindow;
use gtk::Window;
use webkit2gtk::WebView;

pub struct PictureInPicture {
    window: Window,
    web_view: WebView,
    on_close: Box<dyn Fn()>,
}

impl PictureInPicture {
    pub fn new(uri: &str, on_close: Box<dyn Fn()>) -> Self {
        let window = Window::builder()
            .title("XEHbrowse — Picture in Picture")
            .default_size(480, 270)
            .resizable(true)
            .keep_above(true)
            .skip_taskbar_hint(true)
            .decorated(true)
            .build();

        let web_view = WebView::new();
        web_view.set_hexpand(true);
        web_view.set_vexpand(true);
        web_view.load_uri(uri);

        let box_ = gtk::Box::builder()
            .orientation(gtk::Orientation::Vertical)
            .spacing(0)
            .build();

        let bar = gtk::Box::builder()
            .orientation(gtk::Orientation::Horizontal)
            .hexpand(true)
            .margin_top(4)
            .margin_start(4)
            .margin_end(4)
            .margin_bottom(2)
            .build();

        let label = Label::new(Some("Picture in Picture"));
        label.set_xalign(0.0);
        label.set_hexpand(true);
        bar.append(&label);

        let close = gtk::Button::with_label("✕");
        close.add_css_class("flat-button");
        close.set_tooltip_text(Some("Close picture-in-picture"));
        let window_clone = window.clone();
        close.connect_clicked(move |_| {
            window_clone.close();
        });
        bar.append(&close);

        box_.append(&bar);
        box_.append(&web_view);

        window.set_child(Some(&box_));
        window.present();

        let window_clone = window.clone();
        let on_close = on_close;
        window.connect_close_request(move |_| {
            on_close();
            window_clone.close();
            glib::Continue(false)
        });

        PictureInPicture {
            window,
            web_view,
            on_close: Box::new(move || on_close()),
        }
    }

    pub fn web_view(&self) -> &WebView {
        &self.web_view
    }
}

impl Drop for PictureInPicture {
    fn drop(&mut self) {
        (self.on_close)();
    }
}

use gtk::Label;
