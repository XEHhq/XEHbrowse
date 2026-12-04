use gtk::Entry;

pub struct Omnibox {
    entry: Entry,
}

impl Omnibox {
    pub fn new() -> Self {
        let entry = Entry::builder()
            .hexpand(true)
            .placeholder_text("Type an address or a search term")
            .build();
        Omnibox { entry }
    }

    pub fn entry(&self) -> &Entry {
        &self.entry
    }

    pub fn set_uri(&self, uri: &str) {
        self.entry.set_text(uri);
    }

    pub fn uri(&self) -> String {
        self.entry.text().strip().to_string()
    }

    pub fn normalize(&self, uri: &str) -> Option<String> {
        let uri = uri.trim();
        if uri.is_empty() {
            return None;
        }
        if !uri.contains("://") && !uri.contains('.') {
            return Some(format!("https://www.google.com/search?q={}", uri));
        }
        if !uri.contains("://") {
            return Some(format!("https://{}", uri));
        }
        Some(uri.to_string())
    }

    pub fn connect_activate<F>(&self, f: F)
    where
        F: Fn(&Entry) + 'static,
    {
        self.entry.connect_activate(f);
    }
}
