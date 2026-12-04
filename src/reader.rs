use webkit2gtk::WebView;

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
    web_view: WebView,
    enabled: bool,
}

impl Reader {
    pub fn new(web_view: &WebView) -> Self {
        Reader {
            web_view: web_view.clone(),
            enabled: false,
        }
    }

    pub fn toggle(&mut self) -> bool {
        self.enabled = !self.enabled;
        self._apply();
        self.enabled
    }

    pub fn enabled(&self) -> bool {
        self.enabled
    }

    fn _apply(&self) {
        let manager = self.web_view.user_content_manager();
        if self.enabled {
            manager.register_uri_scheme("reader", None);
            self.web_view.load_uri("reader://article");
        } else {
            manager.unregister_uri_scheme("reader");
        }
    }
}
