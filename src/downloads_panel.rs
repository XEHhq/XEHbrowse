pub struct DownloadsPanel {
    downloads: Vec<String>,
}

impl DownloadsPanel {
    pub fn new() -> Self {
        DownloadsPanel {
            downloads: Vec::new(),
        }
    }

    pub fn add_download(&mut self, uri: &str) {
        self.downloads.push(uri.to_string());
    }

    pub fn downloads(&self) -> &[String] {
        &self.downloads
    }
}

impl Default for DownloadsPanel {
    fn default() -> Self {
        Self::new()
    }
}
