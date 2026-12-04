pub struct Updater {
    current_version: String,
    available_version: Option<String>,
    release_url: Option<String>,
    checked_at: std::time::Instant,
}

impl Updater {
    pub fn new(current_version: &str) -> Self {
        Updater {
            current_version: current_version.to_string(),
            available_version: None,
            release_url: None,
            checked_at: std::time::Instant::now(),
        }
    }

    pub fn check(&mut self) -> Option<(String, String)> {
        self.available_version.clone().zip(self.release_url.clone())
    }

    pub fn has_update(&mut self) -> bool {
        self.available_version.is_some()
    }

    pub fn available_version(&self) -> Option<&str> {
        self.available_version.as_deref()
    }

    pub fn release_url(&self) -> Option<&str> {
        self.release_url.as_deref()
    }
}
