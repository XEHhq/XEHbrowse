use crate::omnibox::Omnibox;
use crate::tabs::{Tab, TabManager};
use crate::theme::Theme;
use gtk4::prelude::*;
use gtk4::{ApplicationWindow, Box, Button, Entry, Frame, Label, ScrolledWindow, Separator, Stack};

#[cfg(feature = "webkit")]
use webkit2gtk::{WebView, WebViewExt};

/// Search-inspired CSS: minimal, elegant, tabs down the left,
/// one omnibox field, no toolbar clutter.
const CSS: &str = r#"
* {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

window.browser-window {
    background-color: #ffffff;
}

.sidebar {
    background-color: #f8f9fa;
    border-right: 1px solid #e2e8f0;
    min-width: 270px;
    max-width: 270px;
}

.sidebar-title {
    font-size: 19px;
    font-weight: 600;
    color: #1a1a1a;
}

.sidebar-divider {
    margin: 8px 0;
    min-height: 1px;
    background-color: #e2e8f0;
}

.tab-button {
    text-align: left;
    padding: 10px 16px;
    margin: 4px 12px;
    border-radius: 8px;
    border: none;
    background-color: transparent;
    color: #4a5568;
    font-size: 13px;
    font-weight: 500;
    min-height: 40px;
}

.tab-button:hover {
    background-color: #e2e8f0;
}

.tab-button:checked {
    background-color: #0a74da;
    color: #ffffff;
}

.tab-icon {
    font-size: 16px;
    margin-right: 10px;
}

.tab-title {
    font-weight: 500;
}

.tab-close {
    font-size: 11px;
    min-width: 24px;
    min-height: 24px;
    color: #a0aec0;
}

.tab-close:hover {
    color: #718096;
}

.new-tab-button {
    text-align: left;
    padding: 8px 16px;
    margin: 8px 12px;
    border-radius: 8px;
    border: 1px dashed #cbd5e1;
    background-color: transparent;
    color: #718096;
    font-size: 13px;
    min-height: 36px;
}

.new-tab-button:hover {
    background-color: #f1f5f9;
    border-color: #94a3b8;
    color: #4a5568;
}

.omnibox-frame {
    margin: 16px 16px 8px 16px;
    border-radius: 10px;
    border: 1px solid #cbd5e1;
    background-color: #f8fafc;
}

.omnibox {
    font-size: 14px;
    padding: 10px 16px;
    border-radius: 9px;
    border: none;
    background-color: transparent;
    color: #1a1a1a;
}

.omnibox:focus {
    outline: none;
}

.content {
    background-color: #ffffff;
}

.stack {
    background-color: #ffffff;
}

.placeholder {
    color: #718096;
    font-size: 15px;
    line-height: 1.5;
}

.new-window-button {
    text-align: left;
    padding: 8px 16px;
    margin: 8px 12px;
    border-radius: 8px;
    border: none;
    background-color: transparent;
    color: #718096;
    font-size: 13px;
    min-height: 36px;
}

.new-window-button:hover {
    background-color: #f1f5f9;
    color: #4a5568;
}
"#;

pub struct BrowserWindow {
    window: ApplicationWindow,
    tabs: TabManager,
    omnibox: Omnibox,
    theme: Theme,
    content_stack: Stack,
    tab_sidebar: Box,
    tab_list: Box,

    #[cfg(feature = "webkit")]
    web_view: Option<WebView>,
}

impl BrowserWindow {
    pub fn new(app: &gtk4::Application) -> Self {
        Self::load_css();

        let window = ApplicationWindow::builder()
            .application(app)
            .title("XEHbrowse")
            .default_width(1200)
            .default_height(800)
            .resizable(true)
            .css_classes(&["browser-window"] as &[&str])
            .build();

        let omnibox = Omnibox::new();
        let tabs = TabManager::default();
        let theme = Theme::new();

        // Main horizontal split: sidebar | content
        let root = Box::builder()
            .orientation(gtk4::Orientation::Horizontal)
            .spacing(0)
            .build();

        // ----- Left sidebar (tabs) -----
        let sidebar = Box::builder()
            .orientation(gtk4::Orientation::Vertical)
            .css_classes(&["sidebar"] as &[&str])
            .hexpand(false)
            .vexpand(true)
            .build();

        let sidebar_title = Label::builder()
            .label("XEHbrowse")
            .css_classes(&["sidebar-title"] as &[&str])
            .halign(gtk4::Align::Start)
            .valign(gtk4::Align::Start)
            .build();
        sidebar_title.set_margin_top(20);
        sidebar_title.set_margin_start(20);
        sidebar_title.set_margin_end(20);
        sidebar_title.set_margin_bottom(12);
        sidebar.append(&sidebar_title);

        let divider = Separator::new(gtk4::Orientation::Horizontal);
        divider.set_css_classes(&["sidebar-divider"] as &[&str]);
        sidebar.append(&divider);

        let tab_scroll = ScrolledWindow::builder()
            .hscrollbar_policy(gtk4::PolicyType::Never)
            .vscrollbar_policy(gtk4::PolicyType::Automatic)
            .vexpand(true)
            .build();

        let tab_list = Box::builder()
            .orientation(gtk4::Orientation::Vertical)
            .spacing(0)
            .build();
        tab_scroll.set_child(Some(&tab_list));
        sidebar.append(&tab_scroll);

        let new_tab_button = Button::builder()
            .label("+ New tab")
            .css_classes(&["new-tab-button"] as &[&str])
            .halign(gtk4::Align::Start)
            .build();
        new_tab_button.set_margin_top(8);
        sidebar.append(&new_tab_button);

        // ----- Right content area -----
        let content = Box::builder()
            .orientation(gtk4::Orientation::Vertical)
            .css_classes(&["content"] as &[&str])
            .hexpand(true)
            .vexpand(true)
            .build();

        // Omnibox at top of content
        let omnibox_frame = Frame::builder()
            .css_classes(&["omnibox-frame"] as &[&str])
            .build();
        let omnibox_entry = Entry::builder()
            .hexpand(true)
            .placeholder_text("Type an address or search term")
            .css_classes(&["omnibox"] as &[&str])
            .build();
        omnibox_frame.set_child(Some(&omnibox_entry));
        omnibox_frame.set_margin_top(16);
        omnibox_frame.set_margin_start(16);
        omnibox_frame.set_margin_end(16);
        omnibox_frame.set_margin_bottom(8);
        content.append(&omnibox_frame);

        // Content stack for switching between tabs
        let content_stack = Stack::builder()
            .hexpand(true)
            .vexpand(true)
            .css_classes(&["stack"] as &[&str])
            .build();

        // WebView for page rendering
        #[cfg(feature = "webkit")]
        let web_view = {
            let wv = WebView::new();
            wv.set_hexpand(true);
            wv.set_vexpand(true);
            content_stack.add_titled(&wv, "web_view", "Web View");
            Some(wv)
        };

        #[cfg(feature = "webkit")]
        let web_view_clone = web_view.clone();

        // Placeholder for the welcome state
        let placeholder = Label::builder()
            .label("Welcome to XEHbrowse\n\nType an address or search term above to begin.")
            .css_classes(&["placeholder"] as &[&str])
            .halign(gtk4::Align::Center)
            .valign(gtk4::Align::Center)
            .justify(gtk4::Justification::Center)
            .wrap(true)
            .build();
        content_stack.add_titled(&placeholder, Some("welcome"), "Welcome");

        content.append(&content_stack);

        root.append(&sidebar);
        root.append(&content);

        window.set_child(Some(&root));
        window.present();

        // Wire up omnibox Enter key to navigate
        let omnibox_clone = omnibox.clone();
        omnibox_entry.connect_activate(move |entry| {
            let text = entry.text().to_string();
            let normalized = omnibox_clone.normalize(&text);
            if let Some(url) = normalized {
                eprintln!("Navigate to: {}", url);
                #[cfg(feature = "webkit")]
                {
                    if let Some(wv) = &web_view_clone {
                        wv.load_uri(&url);
                    }
                }
            }
        });

        BrowserWindow {
            window,
            tabs,
            omnibox,
            theme,
            content_stack,
            tab_sidebar: sidebar,
            tab_list,

            #[cfg(feature = "webkit")]
            web_view,
        }
    }

    fn load_css() {
        let css_provider = gtk4::CssProvider::new();
        css_provider.load_from_data(CSS);
        if let Some(display) = gdk4::Display::default() {
            gtk4::style_context_add_provider_for_display(
                &display,
                &css_provider,
                gtk4::STYLE_PROVIDER_PRIORITY_APPLICATION,
            );
        }
    }

    pub fn add_tab_button(&mut self, _tab: &Tab) {
        // Tab button creation is handled by the sidebar refresh.
        // This is kept for integration with TabManager events.
    }
}

#[cfg(feature = "webkit")]
impl BrowserWindow {
    pub fn web_view_for_tab(tab: &Tab) -> WebView {
        let web_view = WebView::new();
        web_view.set_hexpand(true);
        web_view.set_vexpand(true);
        let _ = web_view.load_uri(&tab.uri);
        web_view
    }
}
