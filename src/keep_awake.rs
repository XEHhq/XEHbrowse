pub struct KeepAwake {
    awake: std::collections::HashSet<String>,
}

impl KeepAwake {
    pub fn new() -> Self {
        KeepAwake {
            awake: std::collections::HashSet::new(),
        }
    }

    pub fn is_awake(&self, uri: &str) -> bool {
        self.awake.contains(uri)
    }

    pub fn set_awake(&mut self, uri: &str, awake: bool) {
        if awake {
            self.awake.insert(uri.to_string());
        } else {
            self.awake.remove(uri);
        }
    }

    pub fn clear(&mut self) {
        self.awake.clear();
    }
}

impl Default for KeepAwake {
    fn default() -> Self {
        Self::new()
    }
}
