pub const SHIMMED_CHROME_APIS: &[&str] = &[
    "userScripts",
    "privacy",
    "browsingData",
    "sessions",
    "fileSystem",
    "fontSettings",
    "notifications",
    "speech",
    "oauth sign-in",
];

pub struct Extension {
    pub id: String,
    pub name: String,
    pub version: String,
    pub path: String,
    pub enabled: bool,
}

pub struct Extensions {
    extensions: std::collections::HashMap<String, Extension>,
    enabled: bool,
}

impl Extensions {
    pub fn new() -> Self {
        Extensions {
            extensions: std::collections::HashMap::new(),
            enabled: false,
        }
    }

    pub fn enable(&mut self) {
        self.enabled = true;
    }

    pub fn disable(&mut self) {
        self.enabled = false;
    }

    pub fn add(&mut self, ext_id: String, name: String, version: String, path: String) {
        self.extensions.insert(
            ext_id.clone(),
            Extension {
                id: ext_id,
                name,
                version,
                path,
                enabled: true,
            },
        );
    }

    pub fn remove(&mut self, ext_id: &str) {
        self.extensions.remove(ext_id);
    }

    pub fn all(&self) -> Vec<Extension> {
        self.extensions.values().cloned().collect()
    }

    pub fn shimmed_apis(&self) -> Vec<&'static str> {
        SHIMMED_CHROME_APIS.to_vec()
    }
}

impl Default for Extensions {
    fn default() -> Self {
        Self::new()
    }
}
