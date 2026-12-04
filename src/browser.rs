use crate::downloads_panel::DownloadsPanel;
use crate::extensions::Extensions;
use crate::favicon::FaviconStore;
use crate::keep_awake::KeepAwake;
use crate::omnibox::Omnibox;
use crate::pip::PictureInPicture;
use crate::reader::Reader;
use crate::shield::Shield;
use crate::spaces::Spaces;
use crate::splitview::SplitView;
use crate::storage::{Bookmarks, Downloads, History};
use crate::tabs::{Tab, TabManager};
use crate::theme::{Theme, ThemeMode};
use crate::updater::Updater;
use crate::vault::Vault;
use gdk::Display;
use glib::clone;
use gtk::prelude::*;
use gtk::Box;
use gtk::Button;
use gtk::CssProvider;
use gtk::Entry;
use gtk::GestureClick;
use gtk::Image;
use gtk::Label;
use gtk::ListBox;
use gtk::ListBoxRow;
use gtk::Separator;
use gtk::Stack;
use gtk::StyleContext;
use gtk::Window;
use gtk::WindowExt;
use pango::EllipsizeMode;
use webkit2gtk::WebView;

pub struct BrowserWindow {
    window: Window,
    tabs: TabManager,
    favicon_store: FaviconStore,
    theme: Theme,
    _readers: std::collections::HashMap<usize, Reader>,
    _shields: std::collections::HashMap<usize, Shield>,
    _pip_windows: std::collections::HashMap<usize, PictureInPicture>,
    _split_view: Option<SplitView>,
    history: History,
    bookmarks: Bookmarks,
    downloads: Downloads,
    vault: Vault,
    keep_awake: KeepAwake,
    extensions: Extensions,
    spaces: Spaces,
    updater: Updater,
    downloads_panel: DownloadsPanel,
    // UI widgets
    tab_strip: Box,
    tab_box: Box,
    stack: Stack,
    omnibox: Omnibox,
    back_button: Button,
    forward_button: Button,
    reload_button: Button,
    reader_button: Button,
    bookmark_button: Button,
    pip_button: Button,
    split_button: Button,
    downloads_button: Button,
    keep_awake_button: Button,
    extensions_button: Button,
    spaces_button: Button,
}

impl BrowserWindow {
    pub fn new(app: &gtk::Application) -> Self {
        let window = Window::builder()
            .application(app)
            .title("XEHbrowse")
            .default_width(1100)
            .default_height(740)
            .resizable(true)
            .build();

        let tabs = TabManager::default();
        let favicon_store = FaviconStore::new();
        let theme = Theme::new(&window);

        let root = Box::builder()
            .orientation(gtk::Orientation::Vertical)
            .spacing(0)
            .build();
        window.set_child(Some(&root));

        // Tab strip
        let tab_strip = Box::builder()
            .orientation(gtk::Orientation::Horizontal)
            .hexpand(true)
            .margin_top(4)
            .margin_start(6)
            .margin_end(6)
            .margin_bottom(4)
            .build();
        root.append(&tab_strip);

        let new_tab_button = Button::builder()
            .label("+")
            .css_class("flat-button")
            .tooltip_text("New tab")
            .build();

        let tab_box = Box::builder()
            .orientation(gtk::Orientation::Horizontal)
            .hexpand(true)
            .build();
        tab_strip.append(&new_tab_button);
        tab_strip.append(&tab_box);

        // Navigation bar
        let bar = Box::builder()
            .orientation(gtk::Orientation::Horizontal)
            .hexpand(true)
            .margin_top(6)
            .margin_start(6)
            .margin_end(6)
            .margin_bottom(6)
            .build();
        root.append(&bar);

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

        let sep = Separator::new(gtk::Orientation::Vertical);
        sep.set_margin_start(6);
        sep.set_margin_end(6);
        bar.append(&sep);

        let omnibox = Omnibox::new();
        bar.append(&omnibox.entry());

        let theme_button = Button::builder()
            .label("🌓")
            .css_class("flat-button")
            .tooltip_text("Theme: light / dark / system")
            .build();

        let reader_button = Button::builder()
            .label("Reader")
            .css_class("flat-button")
            .tooltip_text("Reading mode (strip page to article)")
            .build();

        let bookmark_button = Button::builder()
            .label("★")
            .css_class("flat-button")
            .tooltip_text("Bookmark this page")
            .build();

        let pip_button = Button::builder()
            .label("PiP")
            .css_class("flat-button")
            .tooltip_text("Picture-in-picture: float this tab's page")
            .build();

        let split_button = Button::builder()
            .label("Split")
            .css_class("flat-button")
            .tooltip_text("Split view: two pages side by side")
            .build();

        let downloads_button = Button::builder()
            .label("⇓")
            .css_class("flat-button")
            .tooltip_text("Downloads")
            .build();

        let keep_awake_button = Button::builder()
            .label("Awake")
            .css_class("flat-button")
            .tooltip_text("Keep this site awake")
            .build();

        let extensions_button = Button::builder()
            .label("Extensions")
            .css_class("flat-button")
            .tooltip_text("Chrome extensions")
            .build();

        let spaces_button = Button::builder()
            .label("Spaces: Default")
            .css_class("flat-button")
            .tooltip_text("Switch space (tab groups)")
            .build();

        // Content stack
        let stack = Stack::builder().hexpand(true).vexpand(true).build();
        root.append(&stack);

        // Downloads panel
        let downloads_panel = DownloadsPanel::new(Downloads::new());
        downloads_panel.widget().set_visible(false);
        root.append(downloads_panel.widget());

        let mut browser = BrowserWindow {
            window,
            tabs,
            favicon_store: FaviconStore::new(),
            theme,
            _readers: std::collections::HashMap::new(),
            _shields: std::collections::HashMap::new(),
            _pip_windows: std::collections::HashMap::new(),
            _split_view: None,
            history: History::new(),
            bookmarks: Bookmarks::new(),
            downloads: Downloads::new(),
            vault: Vault::new(),
            keep_awake: KeepAwake::new(),
            extensions: Extensions::new(),
            spaces: Spaces::new(),
            updater: Updater::new(crate::version::VERSION, false),
            downloads_panel,
            tab_strip,
            tab_box,
            stack,
            omnibox,
            back_button,
            forward_button,
            reload_button,
            reader_button,
            bookmark_button,
            pip_button,
            split_button,
            downloads_button,
            keep_awake_button,
            extensions_button,
            spaces_button,
        };

        // Set up first tab
        browser._add_tab_ui("https://example.com");

        browser
    }

    fn _add_tab_ui(&mut self, uri: &str) {
        let index = self.tabs.tab_count();
        self.tabs.add_tab(uri, false);

        let tab_index = index;
        let btn = Button::builder()
            .label("New Tab")
            .css_class("flat-button")
            .build();

        let tab_index_clone = tab_index;
        btn.connect_clicked(move |_| {
            let _ = tab_index_clone;
        });

        self.tab_box.append(&btn);

        // Get the web view from the newly added tab
        let web_view = self.tabs.active_tab().unwrap().web_view.clone();
        self.stack.add_named(&web_view, &format!("{}", tab_index));

        let reader = Reader::new(&self.tabs.active_tab().unwrap().web_view);
        let shield = Shield::new(&self.tabs.active_tab().unwrap().web_view);
        self._readers.insert(tab_index, reader);
        self._shields.insert(tab_index, shield);

        self._switch_tab(tab_index);
    }

    fn _switch_tab(&mut self, index: usize) {
        if index >= self.tabs.tab_count() {
            return;
        }
        self.tabs.switch_tab(index);

        // Update tab button styles
        for (i, child) in self.tab_box.children().iter().enumerate() {
            if let Some(btn) = child.downcast_ref::<Button>() {
                if i == index {
                    btn.add_css_class("active-tab");
                } else {
                    btn.remove_css_class("active-tab");
                }
            }
        }

        self.stack.set_visible_child_name(&format!("{}", index));
        if let Some(tab) = self.tabs.active_tab() {
            self.omnibox.set_uri(&tab.uri);
            self.back_button.set_sensitive(tab.web_view.can_go_back());
            self.forward_button
                .set_sensitive(tab.web_view.can_go_forward());
            self.window.set_title(&format!("{} — XEHbrowse", tab.title));
        }
    }

    fn _close_tab(&mut self, index: usize) {
        self.tabs.close_tab(index);
        if index < self.tabs.tab_count() {
            if let Some(tab) = self.tabs.active_tab() {
                self.stack.remove(&tab.web_view);
            }
        }
    }

    fn _on_back(&self) {
        if let Some(tab) = self.tabs.active_tab() {
            tab.web_view.go_back();
        }
    }

    fn _on_forward(&self) {
        if let Some(tab) = self.tabs.active_tab() {
            tab.web_view.go_forward();
        }
    }

    fn _on_reload(&self) {
        if let Some(tab) = self.tabs.active_tab() {
            tab.web_view.reload();
        }
    }

    fn _on_address_activate(&mut self) {
        let uri = self.omnibox.normalize(&self.omnibox.uri());
        if let Some(uri) = uri {
            if let Some(tab) = self.tabs.active_tab_mut() {
                tab.web_view.load_uri(&uri);
            }
        }
    }

    fn _on_theme_toggle(&mut self) {
        let order = [ThemeMode::System, ThemeMode::Light, ThemeMode::Dark];
        let cur = self.theme.mode();
        let nxt = order
            .iter()
            .cycle()
            .skip_while(|&m| *m != cur)
            .nth(1)
            .unwrap_or(&ThemeMode::System);
        self.theme.set_mode(*nxt);
    }

    fn _on_reader_toggle(&mut self) {
        if let Some(index) = self.tabs.active_index.checked_sub(0) {
            if index < self.tabs.tab_count() {
                let reader = self._readers.get_mut(&index).unwrap();
                let _on = reader.toggle();
            }
        }
    }

    fn _on_pip_toggle(&mut self) {
        if let Some(index) = self.tabs.active_index.checked_sub(0) {
            if index < self.tabs.tab_count() {
                let tab = &self.tabs.tabs()[index];
                let uri = tab.web_view.uri().unwrap_or_default();
                let pip = PictureInPicture::new(
                    &uri,
                    Box::new(move || {
                        // Close handler
                    }),
                );
                self._pip_windows.insert(index, pip);
            }
        }
    }

    fn _on_split_toggle(&mut self) {
        if self._split_view.is_some() {
            self._close_split_view();
        } else {
            if let Some(tab) = self.tabs.active_tab() {
                let uri = tab
                    .web_view
                    .uri()
                    .unwrap_or_else(|| "https://example.com".to_string());
                let split = SplitView::new(|| {}, &uri);
                self.stack.add_named(split.paned(), "split");
                self._split_view = Some(split);
                self.stack.set_visible_child_name("split");
            }
        }
    }

    fn _close_split_view(&mut self) {
        if let Some(split) = self._split_view.take() {
            self.stack.remove(split.paned());
        }
        if let Some(index) = self.tabs.active_index.checked_sub(0) {
            if index < self.tabs.tab_count() {
                self.stack.set_visible_child_name(&index.to_string());
            }
        }
    }

    fn _on_bookmark_toggle(&mut self) {
        if let Some(tab) = self.tabs.active_tab() {
            let uri = tab.web_view.uri().unwrap_or_default();
            let title = tab.web_view.title().unwrap_or_default();
            if self.bookmarks.has(&uri) {
                self.bookmarks.remove(&uri);
            } else {
                self.bookmarks.add(&uri, &title);
            }
        }
    }

    fn _on_downloads_toggle(&mut self) {
        let visible = self.downloads_panel.widget().is_visible();
        self.downloads_panel.widget().set_visible(!visible);
        if !visible {
            self.downloads_panel.refresh();
        }
    }

    fn _on_keep_awake_toggle(&mut self) {
        if let Some(tab) = self.tabs.active_tab() {
            let uri = tab.web_view.uri().unwrap_or_default();
            let awake = !self.keep_awake.is_awake(&uri);
            self.keep_awake.set_awake(&uri, awake);
        }
    }

    fn _on_extensions_click(&self) {
        // Stub dialog
    }

    fn _on_spaces_click(&mut self) {
        // Spaces dropdown
    }

    fn _refresh_bookmark_button(&mut self) {
        if let Some(tab) = self.tabs.active_tab() {
            let uri = tab.web_view.uri().unwrap_or_default();
            // Update button style based on bookmarks.has(&uri)
        }
    }

    fn _save_session(&mut self) {
        crate::session::save_session(self.tabs.tabs());
    }

    pub fn present(&self) {
        self.window.present();
    }
}
