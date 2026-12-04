pub const READER_CSS: &str = r#"
article, .article, .post, .entry, main, [role=main] {
    max-width: 720px;
    margin: 2rem auto;
    font-size: 1.15rem;
    line-height: 1.7;
    color: #1a1a1a;
}
header, nav, aside, .sidebar, .advertisement, .ads, .cookie-banner,
#comments, .related, .share, .newsletter, footer {
    display: none !important;
}
"#;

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
