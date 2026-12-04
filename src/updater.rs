pub struct Updater {
    current_version: String,
    available_version: Option<String>,
    checked_at: std::time::Instant,
}

impl Updater {
    pub fn new(current_version: &str) -> Self {
        Updater {
            current_version: current_version.to_string(),
            available_version: None,
            checked_at: std::time::Instant::now(),
        }
    }

    pub fn check(&mut self) -> Option<String> {
        self.available_version.clone()
    }

    pub fn available_version(&self) -> Option<&str> {
        self.available_version.as_deref()
    }
}
