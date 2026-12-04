pub const BLOCKLIST: &[&str] = &[
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "adobedtm.com",
    "amazon-adsystem.com",
    "adsystem.com",
];

pub struct Shield {
    enabled: bool,
}

impl Shield {
    pub fn new() -> Self {
        Shield { enabled: true }
    }

    pub fn enable(&mut self) {
        self.enabled = true;
    }

    pub fn disable(&mut self) {
        self.enabled = false;
    }

    pub fn enabled(&self) -> bool {
        self.enabled
    }

    pub fn blocklist(&self) -> &[&str] {
        BLOCKLIST
    }
}
