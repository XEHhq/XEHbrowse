pub struct Spaces {
    spaces: std::collections::HashMap<String, Vec<String>>,
    active: String,
}

impl Spaces {
    pub fn new() -> Self {
        let mut spaces = std::collections::HashMap::new();
        spaces.insert("Default".to_string(), Vec::new());
        Spaces {
            spaces,
            active: "Default".to_string(),
        }
    }

    pub fn list_names(&self) -> Vec<String> {
        self.spaces.keys().cloned().collect()
    }

    pub fn active(&self) -> String {
        self.active.clone()
    }

    pub fn switch(&mut self, name: &str) {
        if self.spaces.contains_key(name) {
            self.active = name.to_string();
        }
    }

    pub fn add_tab(&mut self, uri: &str) {
        if let Some(tabs) = self.spaces.get_mut(&self.active) {
            tabs.push(uri.to_string());
        }
    }

    pub fn active_tabs(&self) -> Vec<String> {
        self.spaces.get(&self.active).cloned().unwrap_or_default()
    }

    pub fn remove_tab(&mut self, uri: &str) {
        if let Some(tabs) = self.spaces.get_mut(&self.active) {
            tabs.retain(|t| t != uri);
        }
    }

    pub fn set_pinned(&mut self, _uri: &str, _pinned: bool) {
        // Not implemented for simple string-based tabs
    }
}

impl Default for Spaces {
    fn default() -> Self {
        Self::new()
    }
}
