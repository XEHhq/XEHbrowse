pub struct Session {
    tabs: Vec<String>,
}

impl Session {
    pub fn new() -> Self {
        Session { tabs: Vec::new() }
    }

    pub fn save(&self, _tabs: &[crate::tabs::Tab]) {}
    pub fn load(&self) -> Option<Vec<String>> {
        None
    }
}

impl Default for Session {
    fn default() -> Self {
        Self::new()
    }
}
