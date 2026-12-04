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

fn store_path(name: &str) -> PathBuf {
    data_dir().join(name)
}

fn ensure_dir() {
    let _ = fs::create_dir_all(data_dir());
}

fn load(name: &str, default: serde_json::Value) -> serde_json::Value {
    let path = store_path(name);
    if !path.exists() {
        return default;
    }
    match fs::read_to_string(&path) {
        Ok(content) => serde_json::from_str(&content).unwrap_or(default),
        Err(_) => default,
    }
}

fn save(name: &str, data: &serde_json::Value) {
    ensure_dir();
    let path = store_path(name);
    let tmp = path.with_extension(format!(
        "{}.tmp",
        path.extension().unwrap_or_default().to_string_lossy()
    ));
    if let Ok(json) = serde_json::to_string_pretty(data) {
        let _ = fs::write(&tmp, &json);
        let _ = std::fs::rename(&tmp, &path);
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HistoryEntry {
    pub uri: String,
    pub title: String,
    pub visited_at: f64,
}

pub struct History {
    pub entries: Vec<HistoryEntry>,
}

impl History {
    pub fn new() -> Self {
        let entries: Vec<HistoryEntry> =
            match load("history.json", serde_json::Value::Array(vec![])) {
                serde_json::Value::Array(arr) => arr
                    .into_iter()
                    .filter_map(|v| serde_json::from_value(v).ok())
                    .collect(),
                _ => vec![],
            };
        History { entries }
    }

    pub fn add(&mut self, uri: &str, title: &str) {
        self.entries.retain(|e| e.uri != uri);
        self.entries.insert(
            0,
            HistoryEntry {
                uri: uri.to_string(),
                title: title.to_string(),
                visited_at: std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH)
                    .unwrap_or_default()
                    .as_secs_f64(),
            },
        );
        self.entries.truncate(5000);
        self.save();
    }

    pub fn all(&self) -> Vec<HistoryEntry> {
        self.entries.clone()
    }

    fn save(&self) {
        let data = serde_json::to_value(&self.entries).unwrap_or_default();
        save("history.json", &data);
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BookmarkEntry {
    pub uri: String,
    pub title: String,
    pub added_at: f64,
}

pub struct Bookmarks {
    pub entries: Vec<BookmarkEntry>,
}

impl Bookmarks {
    pub fn new() -> Self {
        let entries: Vec<BookmarkEntry> =
            match load("bookmarks.json", serde_json::Value::Array(vec![])) {
                serde_json::Value::Array(arr) => arr
                    .into_iter()
                    .filter_map(|v| serde_json::from_value(v).ok())
                    .collect(),
                _ => vec![],
            };
        Bookmarks { entries }
    }

    pub fn add(&mut self, uri: &str, title: &str) {
        if self.entries.iter().any(|e| e.uri == uri) {
            return;
        }
        self.entries.push(BookmarkEntry {
            uri: uri.to_string(),
            title: title.to_string(),
            added_at: std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs_f64(),
        });
        self.save();
    }

    pub fn remove(&mut self, uri: &str) {
        self.entries.retain(|e| e.uri != uri);
        self.save();
    }

    pub fn all(&self) -> Vec<BookmarkEntry> {
        self.entries.clone()
    }

    pub fn has(&self, uri: &str) -> bool {
        self.entries.iter().any(|e| e.uri == uri)
    }

    fn save(&self) {
        let data = serde_json::to_value(&self.entries).unwrap_or_default();
        save("bookmarks.json", &data);
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DownloadEntry {
    pub uri: String,
    pub path: String,
    pub state: String,
    pub downloaded_at: f64,
}

pub struct Downloads {
    pub entries: Vec<DownloadEntry>,
}

impl Downloads {
    pub fn new() -> Self {
        let entries: Vec<DownloadEntry> =
            match load("downloads.json", serde_json::Value::Array(vec![])) {
                serde_json::Value::Array(arr) => arr
                    .into_iter()
                    .filter_map(|v| serde_json::from_value(v).ok())
                    .collect(),
                _ => vec![],
            };
        Downloads { entries }
    }

    pub fn add(&mut self, uri: &str, path: &str, state: &str) {
        self.entries.push(DownloadEntry {
            uri: uri.to_string(),
            path: path.to_string(),
            state: state.to_string(),
            downloaded_at: std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs_f64(),
        });
        self.save();
    }

    pub fn all(&self) -> Vec<DownloadEntry> {
        self.entries.clone()
    }

    fn save(&self) {
        let data = serde_json::to_value(&self.entries).unwrap_or_default();
        save("downloads.json", &data);
    }
}
