use serde::{Deserialize, Serialize};
use std::fs;
use std::path::PathBuf;

fn data_dir() -> PathBuf {
    let env = std::env::var("XDG_DATA_HOME").ok();
    let base = env.map(PathBuf::from).unwrap_or_else(|| {
        dirs::home_dir()
            .unwrap_or_default()
            .join(".local")
            .join("share")
    });
    base.join("xeHbrowse")
}

fn spaces_path() -> PathBuf {
    data_dir().join("spaces.json")
}

fn load_spaces() -> Option<serde_json::Value> {
    let path = spaces_path();
    if !path.exists() {
        return None;
    }
    fs::read_to_string(&path).ok()?.parse().ok()
}

fn save_spaces(spaces: &serde_json::Value) {
    let dir = data_dir();
    let _ = fs::create_dir_all(&dir);
    let path = spaces_path();
    let tmp = path.with_extension("tmp");
    if let Ok(json) = serde_json::to_string_pretty(spaces) {
        let _ = fs::write(&tmp, &json);
        let _ = std::fs::rename(&tmp, &path);
    }
}

pub struct Spaces {
    spaces: serde_json::Value,
    active: String,
}

impl Spaces {
    pub fn new() -> Self {
        let spaces = load_spaces().unwrap_or_else(|| serde_json::json!({"Default": {"tabs": []}}));
        let active = "Default".to_string();
        Spaces { spaces, active }
    }

    pub fn list_names(&self) -> Vec<String> {
        self.spaces
            .as_object()
            .map(|m| m.keys().cloned().collect())
            .unwrap_or_default()
    }

    pub fn active(&self) -> &str {
        &self.active
    }

    pub fn active_tabs(&self) -> Vec<serde_json::Value> {
        self.spaces
            .get(self.active)
            .and_then(|s| s.get("tabs"))
            .and_then(|t| t.as_array())
            .map(|a| a.clone())
            .unwrap_or_default()
    }

    pub fn create(&mut self, name: &str) -> String {
        if !self
            .spaces
            .as_object()
            .map(|m| m.contains_key(name))
            .unwrap_or(false)
        {
            self.spaces
                .as_object_mut()
                .unwrap()
                .insert(name.to_string(), serde_json::json!({"tabs": []}));
            save_spaces(&self.spaces);
        }
        name.to_string()
    }

    pub fn switch(&mut self, name: &str) -> String {
        if self
            .spaces
            .as_object()
            .map(|m| m.contains_key(name))
            .unwrap_or(false)
        {
            self.active = name.to_string();
        }
        self.active.clone()
    }

    pub fn add_tab(&mut self, uri: &str, pinned: bool) {
        let tabs = self
            .spaces
            .get_mut(self.active)
            .and_then(|s| s.get_mut("tabs"))
            .and_then(|t| t.as_array_mut());
        if let Some(tabs) = tabs {
            tabs.push(serde_json::json!({
                "uri": uri,
                "pinned": pinned
            }));
        }
        save_spaces(&self.spaces);
    }

    pub fn remove_tab(&mut self, uri: &str) {
        let tabs = self
            .spaces
            .get_mut(self.active)
            .and_then(|s| s.get_mut("tabs"))
            .and_then(|t| t.as_array_mut());
        if let Some(tabs) = tabs {
            tabs.retain(|t| t.get("uri").and_then(|u| u.as_str()) != Some(uri));
        }
        save_spaces(&self.spaces);
    }

    pub fn set_pinned(&mut self, uri: &str, pinned: bool) {
        let tabs = self
            .spaces
            .get_mut(self.active)
            .and_then(|s| s.get_mut("tabs"))
            .and_then(|t| t.as_array_mut());
        if let Some(tabs) = tabs {
            for t in tabs.iter_mut() {
                if t.get("uri").and_then(|u| u.as_str()) == Some(uri) {
                    t["pinned"] = serde_json::json!(pinned);
                }
            }
        }
        save_spaces(&self.spaces);
    }
}

impl Default for Spaces {
    fn default() -> Self {
        Self::new()
    }
}
