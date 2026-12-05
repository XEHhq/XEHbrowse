pub struct Storage {
    history: Vec<String>,
    bookmarks: Vec<String>,
}

impl Storage {
    pub fn new() -> Self {
        Storage {
            history: Vec::new(),
            bookmarks: Vec::new(),
        }
    }

    pub fn add_history(&mut self, uri: &str) {
        self.history.push(uri.to_string());
    }

    pub fn history(&self) -> &[String] {
        &self.history
    }

    pub fn add_bookmark(&mut self, uri: &str) {
        if !self.bookmarks.iter().any(|u| u == uri) {
            self.bookmarks.push(uri.to_string());
        }
    }

    pub fn bookmarks(&self) -> &[String] {
        &self.bookmarks
    }
}

impl Default for Storage {
    fn default() -> Self {
        Self::new()
    }
}
