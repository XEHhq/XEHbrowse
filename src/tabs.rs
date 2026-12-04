use crate::favicon::FaviconStore;
use webkit2gtk::WebView;

pub struct Tab {
    pub web_view: WebView,
    pub uri: String,
    pub title: String,
    pub pinned: bool,
    pub favicon: Option<glib::Bytes>,
}

impl Tab {
    pub fn new(uri: &str, pinned: bool) -> Self {
        let web_view = WebView::new();
        web_view.set_hexpand(true);
        web_view.set_vexpand(true);
        web_view.load_uri(uri);

        Tab {
            web_view,
            uri: uri.to_string(),
            title: "New Tab".to_string(),
            pinned,
            favicon: None,
        }
    }
}

pub struct TabManager {
    tabs: Vec<Tab>,
    active_index: usize,
    pub favicon_store: FaviconStore,
}

impl TabManager {
    pub fn new() -> Self {
        TabManager {
            tabs: Vec::new(),
            active_index: 0,
            favicon_store: FaviconStore::new(),
        }
    }

    pub fn add_tab(&mut self, uri: &str, pinned: bool) -> usize {
        let tab = Tab::new(uri, pinned);
        let index = self.tabs.len();
        self.tabs.push(tab);
        self.active_index = index;
        index
    }

    pub fn close_tab(&mut self, index: usize) -> bool {
        if self.tabs.is_empty() {
            return false;
        }
        self.tabs.remove(index);
        if self.tabs.is_empty() {
            self.active_index = 0;
        } else if index >= self.tabs.len() {
            self.active_index = self.tabs.len() - 1;
        }
        true
    }

    pub fn switch_tab(&mut self, index: usize) -> bool {
        if index >= self.tabs.len() {
            return false;
        }
        self.active_index = index;
        true
    }

    pub fn active_tab(&self) -> Option<&Tab> {
        self.tabs.get(self.active_index)
    }

    pub fn active_tab_mut(&mut self) -> Option<&mut Tab> {
        self.tabs.get_mut(self.active_index)
    }

    pub fn tab_count(&self) -> usize {
        self.tabs.len()
    }

    pub fn active_index(&self) -> usize {
        self.active_index
    }

    pub fn tabs(&self) -> &[Tab] {
        &self.tabs
    }
}

impl Default for TabManager {
    fn default() -> Self {
        let mut tm = TabManager::new();
        tm.add_tab("https://example.com", false);
        tm
    }
}
