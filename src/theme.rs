pub const LIGHT_BG: &str = "#ffffff";
pub const LIGHT_SURFACE: &str = "#f7f7f7";
pub const LIGHT_TEXT: &str = "#1a1a1a";
pub const LIGHT_MUTED: &str = "#666666";
pub const LIGHT_ACCENT: &str = "#0a74da";
pub const LIGHT_BORDER: &str = "#d9d9d9";

pub const DARK_BG: &str = "#1a1a1a";
pub const DARK_SURFACE: &str = "#252525";
pub const DARK_TEXT: &str = "#e5e5e5";
pub const DARK_MUTED: &str = "#999999";
pub const DARK_ACCENT: &str = "#3a9df5";
pub const DARK_BORDER: &str = "#3a3a3a";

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
                LIGHT_BG,
                LIGHT_SURFACE,
                LIGHT_TEXT,
                LIGHT_MUTED,
                LIGHT_ACCENT,
                LIGHT_BORDER,
            ),
            ThemeMode::Dark => (
                DARK_BG,
                DARK_SURFACE,
                DARK_TEXT,
                DARK_MUTED,
                DARK_ACCENT,
                DARK_BORDER,
            ),
            ThemeMode::System => {
                if cfg!(target_os = "linux") {
                    // Default to light for now; system detection can be added later
                    LIGHT_VALUES
                } else {
                    LIGHT_VALUES
                }
            }
        }
    }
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

pub struct LIGHT {
    pub bg: &'static str,
    pub surface: &'static str,
    pub text: &'static str,
    pub muted: &'static str,
    pub accent: &'static str,
    pub border: &'static str,
}
