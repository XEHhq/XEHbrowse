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

    pub fn set(&mut self, uri: &str, data: Vec<u8>) {
        self.cache.insert(uri.to_string(), data);
    }

    pub fn clear(&mut self, uri: &str) {
        self.cache.remove(uri);
    }
}

impl Default for FaviconStore {
    fn default() -> Self {
        Self::new()
    }
}
