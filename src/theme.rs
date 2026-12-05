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
}

impl Default for Theme {
    fn default() -> Self {
        Self::new()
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
