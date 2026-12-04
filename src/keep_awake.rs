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
        self._apply_inhibitor();
    }

    pub fn clear(&mut self) {
        self.awake.clear();
        self._release_inhibitor();
    }

    fn _apply_inhibitor(&self) {
        // Placeholder for systemd-inhibit ("idle" + "sleep").
        // Wire up when a signing/inhibitor path is available at release.
    }

    fn _release_inhibitor(&self) {
        // Placeholder
    }
}

impl Default for KeepAwake {
    fn default() -> Self {
        Self::new()
    }
}
