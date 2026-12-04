pub struct SplitView {
    left_uri: String,
    right_uri: String,
}

impl SplitView {
    pub fn new(left_uri: &str, right_uri: &str) -> Self {
        SplitView {
            left_uri: left_uri.to_string(),
            right_uri: right_uri.to_string(),
        }
    }

    pub fn left_uri(&self) -> &str {
        &self.left_uri
    }
    pub fn right_uri(&self) -> &str {
        &self.right_uri
    }

    pub fn set_left_uri(&mut self, uri: &str) {
        self.left_uri = uri.to_string();
    }

    pub fn set_right_uri(&mut self, uri: &str) {
        self.right_uri = uri.to_string();
    }
}

impl Default for SplitView {
    fn default() -> Self {
        SplitView {
            left_uri: "https://example.com".to_string(),
            right_uri: "https://example.com".to_string(),
        }
    }
}
