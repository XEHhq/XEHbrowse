use glib::Bytes;

pub struct FaviconStore {
    cache: std::collections::HashMap<String, Bytes>,
}

impl FaviconStore {
    pub fn new() -> Self {
        FaviconStore {
            cache: std::collections::HashMap::new(),
        }
    }

    pub fn get(&self, uri: &str) -> Option<&Bytes> {
        self.cache.get(uri)
    }

    pub fn set(&mut self, uri: String, pixbuf: Bytes) {
        self.cache.insert(uri, pixbuf);
    }

    pub fn clear(&mut self, uri: &str) {
        self.cache.remove(uri);
    }
}
