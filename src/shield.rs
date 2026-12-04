use webkit2gtk::WebView;

pub const BLOCKLIST: &[&str] = &[
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "adobedtm.com",
    "amazon-adsystem.com",
    "adsystem.com",
];

pub struct Shield {
    web_view: WebView,
    enabled: bool,
}

impl Shield {
    pub fn new(web_view: &WebView) -> Self {
        Shield {
            web_view: web_view.clone(),
            enabled: true,
        }
    }

    pub fn enable(&mut self) {
        self.enabled = true;
        self._apply();
    }

    pub fn disable(&mut self) {
        self.enabled = false;
        self._apply();
    }

    pub fn enabled(&self) -> bool {
        self.enabled
    }

    fn _apply(&self) {
        let manager = self.web_view.user_content_manager();
        if !self.enabled {
            return;
        }
        let rules: Vec<String> = BLOCKLIST
            .iter()
            .enumerate()
            .map(|(i, host)| {
                format!(
                    r#"{{"action":{{"type":"block"}},"trigger":{{"url-filter":"||{}^","load-type":["third-party"]}}}}"#,
                    host
                )
            })
            .collect();
        let source = format!("[{}]", rules.join(","));
        manager.register_uri_scheme("shield-block", None);
    }
}
