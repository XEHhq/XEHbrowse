use gtk::CssProvider;
use gtk::Settings;
use gtk::StyleContext;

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

pub struct Theme {
    window: gtk::Window,
    provider: CssProvider,
    mode: ThemeMode,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum ThemeMode {
    System,
    Light,
    Dark,
}

impl Theme {
    pub fn new(window: &gtk::Window) -> Self {
        let provider = CssProvider::new();
        let theme = Theme {
            window: window.clone(),
            provider,
            mode: ThemeMode::System,
        };
        theme.apply();
        theme
    }

    fn colors(&self) -> &LIGHT {
        match self.mode {
            ThemeMode::Light => &LIGHT_VALUES,
            ThemeMode::Dark => &DARK_VALUES,
            ThemeMode::System => {
                if let Some(settings) = Settings::default() {
                    if settings.property_bool("gtk-application-prefer-dark-theme") {
                        return &DARK_VALUES;
                    }
                }
                &LIGHT_VALUES
            }
        }
    }

    pub fn set_mode(&mut self, mode: ThemeMode) {
        self.mode = mode;
        self.apply();
    }

    pub fn mode(&self) -> ThemeMode {
        self.mode
    }

    fn apply(&self) {
        let c = self.colors();
        let css = format!(
            r#"
            window {{
                background-color: {};
                color: {};
                font-family: system-ui, sans-serif;
            }}
            box {{ color: {}; }}
            entry {{
                background-color: {};
                color: {};
                border: 1px solid {};
                border-radius: 6px;
                padding: 6px 10px;
                min-height: 34px;
            }}
            button {{
                background-color: {};
                color: {};
                border: 1px solid {};
                border-radius: 6px;
                padding: 6px 10px;
                min-height: 32px;
            }}
            button.active-tab {{
                font-weight: bold;
                border-bottom: 2px solid {};
            }}
            separator {{ color: {}; }}
            "#,
            c.bg,
            c.text,
            c.text,
            c.surface,
            c.text,
            c.border,
            c.surface,
            c.text,
            c.border,
            c.accent,
            c.border
        );
        self.provider.load_from_data(css.as_bytes()).ok();
        StyleContext::add_provider_for_display(
            &self.window.display(),
            &self.provider,
            gtk::STYLE_PROVIDER_PRIORITY_APPLICATION,
        );
    }
}
