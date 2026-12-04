pub struct Theme {
    mode: ThemeMode,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum ThemeMode {
    System,
    Light,
    Dark,
}

impl Theme {
    pub fn new() -> Self {
        Theme { mode: ThemeMode::System }
    }

    pub fn set_mode(&mut self, mode: ThemeMode) {
        self.mode = mode;
    }

    pub fn mode(&self) -> ThemeMode {
        self.mode
    }

    pub fn colors(&self) -> (&'static str, &'static str, &'static str, &'static str, &'static str, &'static str) {
        match self.mode {
            ThemeMode::Light => (
                "#ffffff", "#f7f7f7", "#1a1a1a", "#666666", "#0a74da", "#d9d9d9",
            ),
            ThemeMode::Dark => (
                "#1a1a1a", "#252525", "#e5e5e5", "#999999", "#3a9df5", "#3a3a3a",
            ),
            ThemeMode::System => (
                "#ffffff", "#f7f7f7", "#1a1a1a", "#666666", "#0a74da", "#d9d9d9",
            ),
        }
    }
}
