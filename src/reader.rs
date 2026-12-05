pub struct Reader {
    enabled: bool,
}

impl Reader {
    pub fn new() -> Self {
        Reader { enabled: false }
    }

    pub fn toggle(&mut self) -> bool {
        self.enabled = !self.enabled;
        self.enabled
    }

    pub fn enabled(&self) -> bool {
        self.enabled
    }
}

impl Default for Reader {
    fn default() -> Self {
        Self::new()
    }
}
