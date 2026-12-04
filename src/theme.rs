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
        Theme {
            mode: ThemeMode::System,
        }
    }

    pub fn set_mode(&mut self, mode: ThemeMode) {
        self.mode = mode;
    }

    pub fn mode(&self) -> ThemeMode {
        self.mode
    }

    pub fn colors(
        &self,
    ) -> (
        &'static str,
        &'static str,
        &'static str,
        &'static str,
        &'static str,
        &'static str,
    ) {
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

pub struct LIGHT {
    pub bg: &'static str,
    pub surface: &'static str,
    pub text: &'static str,
    pub muted: &'static str,
    pub accent: &'static str,
    pub border: &'static str,
}

pub const LIGHT_VALUES: LIGHT = LIGHT {
    bg: "#ffffff",
    surface: "#f7f7f7",
    text: "#1a1a1a",
    muted: "#666666",
    accent: "#0a74da",
    border: "#d9d9d9",
};

pub const DARK_VALUES: LIGHT = LIGHT {
    bg: "#1a1a1a",
    surface: "#252525",
    text: "#e5e5e5",
    muted: "#999999",
    accent: "#3a9df5",
    border: "#3a3a3a",
};
