pub struct Omnibox {
    uri: String,
}

impl Omnibox {
    pub fn new() -> Self {
        Omnibox {
            uri: String::new(),
        }
    }

    pub fn set_uri(&mut self, uri: &str) {
        self.uri = uri.to_string();
    }

    pub fn uri(&self) -> &str {
        &self.uri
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
}
