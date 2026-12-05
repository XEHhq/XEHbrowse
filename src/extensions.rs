#[derive(Clone)]
pub struct ExtensionInfo {
    pub id: String,
    pub name: String,
    pub version: String,
    pub path: String,
}

pub struct Extensions {
    extensions: std::collections::HashMap<String, ExtensionInfo>,
}

impl Extensions {
    pub fn new() -> Self {
        Extensions {
            extensions: std::collections::HashMap::new(),
        }
    }

    pub fn add(&mut self, ext_id: &str, name: &str, version: &str, path: &str) {
        self.extensions.insert(
            ext_id.to_string(),
            ExtensionInfo {
                id: ext_id.to_string(),
                name: name.to_string(),
                version: version.to_string(),
                path: path.to_string(),
            },
        );
    }

    pub fn remove(&mut self, ext_id: &str) {
        self.extensions.remove(ext_id);
    }

    pub fn all(&self) -> Vec<ExtensionInfo> {
        self.extensions.values().cloned().collect()
    }

    pub fn shimmed_apis(&self) -> Vec<&'static str> {
        vec![
            "userScripts",
            "privacy",
            "browsingData",
            "sessions",
            "fileSystem",
            "fontSettings",
            "notifications",
            "speech",
            "oauth sign-in",
        ]
    }
}

impl Default for Extensions {
    fn default() -> Self {
        Self::new()
    }
}
