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
use gtk::ApplicationWindow;
use gtk::Box;
use gtk::Button;
use gtk::Entry;
use gtk::Separator;
use gtk::Stack;
use gtk::Window;
use gtk::WindowExt;
use gtk::prelude::*;
use webkit2gtk::WebView;

pub struct BrowserWindow {
    window: ApplicationWindow,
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
    pub fn new(app: &gtk4::Application) -> Self {
        let window = ApplicationWindow::builder()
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

        let tab_strip = Box::builder()
            .orientation(gtk::Orientation::Horizontal)
            .hexpand(true)
            .margin_top(4)
            .margin_start(6)
            .margin_end(6)
            .margin_bottom(4)
            .build();

        let tab_box = Box::builder()
            .orientation(gtk::Orientation::Horizontal)
            .hexpand(true)
            .build();

        let new_tab_button = Button::builder()
            .label("+")
            .css_class("flat-button")
            .tooltip_text("New tab")
            .build();

        tab_strip.append(&new_tab_button);
        tab_strip.append(&tab_box);

        let bar = Box::builder()
            .orientation(gtk::Orientation::Horizontal)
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

        bar.append(&theme_button);

        let reader_button = Button::builder()
            .label("Reader")
            .css_class("flat-button")
            .tooltip_text("Reading mode")
            .build();

        bar.append(&reader_button);

        let bookmark_button = Button::builder()
            .label("★")
            .css_class("flat-button")
            .tooltip_text("Bookmark this page")
            .build();

        bar.append(&bookmark_button);

        root.append(&tab_strip);
        root.append(&bar);
        root.append(&stack);

        let stack = Stack::builder()
            .hexpand(true)
            .vexpand(true)
            .build();

        root.append(&stack);

        BrowserWindow {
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
            updater: Updater::new(crate::version::VERSION),
            downloads_panel: DownloadsPanel::new(),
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
        }
    }
}
