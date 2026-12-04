pub struct PipWindow {
    uri: String,
}

impl PipWindow {
    pub fn new(uri: &str) -> Self {
        PipWindow {
            uri: uri.to_string(),
        }
    }

    pub fn uri(&self) -> &str {
        &self.uri
    }
}
