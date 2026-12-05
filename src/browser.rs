use crate::omnibox::Omnibox;
use crate::tabs::TabManager;
use crate::theme::Theme;
use gtk4::ApplicationWindow;
use gtk4::Box;
use gtk4::Button;
use gtk4::Entry;
use gtk4::Separator;
use gtk4::Stack;
use gtk4::Window;
use gtk4::WindowExt;
use gtk4::prelude::*;
use webkit2gtk::WebView;
use webkit2gtk::WebViewExt;
use webkit2gtk::WebViewExt;

pub struct BrowserWindow {
    window: ApplicationWindow,
    tabs: TabManager,
    omnibox: Omnibox,
    theme: Theme,
    web_view: WebView,
    back_button: Button,
    forward_button: Button,
    address_entry: Entry,
}

impl BrowserWindow {
    pub fn new(app: &gtk4::Application) -> Self {
        let window = ApplicationWindow::builder()
            .application(app)
            .title("XEHbrowse")
            .default_width(1100)
            .default_height(740)
            .resizable(true)
            .build();

        let web_view = WebView::new();
        web_view.set_hexpand(true);
        web_view.set_vexpand(true);
        web_view.load_uri("https://example.com");

        let omnibox = Omnibox::new();
        let tabs = TabManager::default();
        let theme = Theme::new(&window);

        let root = Box::builder()
            .orientation(gtk4::Orientation::Vertical)
            .spacing(0)
            .build();

        let bar = Box::builder()
            .orientation(gtk4::Orientation::Horizontal)
            .hexpand(true)
            .margin_top(6)
            .margin_start(6)
            .margin_end(6)
            .margin_bottom(6)
            .build();

        let back_button = Button::builder()
            .label("<")
            .css_class("flat-button")
            .sensitive(false)
            .tooltip_text("Back")
            .build();

        let forward_button = Button::builder()
            .label(">")
            .css_class("flat-button")
            .sensitive(false)
            .tooltip_text("Forward")
            .build();

        let reload_button = Button::builder()
            .label("Reload")
            .css_class("flat-button")
            .tooltip_text("Reload")
            .build();

        bar.append(&back_button);
        bar.append(&forward_button);
        bar.append(&reload_button);

        let sep = Separator::new(gtk4::Orientation::Vertical);
        sep.set_margin_start(6);
        sep.set_margin_end(6);
        bar.append(&sep);

        let entry = Entry::builder()
            .hexpand(true)
            .placeholder_text("Type an address or search term")
            .build();
        bar.append(&entry);

        root.append(&bar);
        root.append(&web_view);

        window.set_child(Some(&root));
        window.present();

        BrowserWindow {
            window,
            tabs,
            omnibox,
            theme,
            web_view,
            back_button,
            forward_button,
            address_entry: entry,
        }
    }
}
