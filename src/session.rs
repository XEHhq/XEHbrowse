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

static SESSION_PATH_STR: &str = "session.json";

pub struct TabEntry {
    pub uri: String,
    pub pinned: bool,
}

pub fn save_session(tabs: &[crate::tabs::Tab]) {
    let dir = data_dir();
    let _ = fs::create_dir_all(&dir);
    let path = dir.join(SESSION_PATH_STR);
    let data = serde_json::json!({
        "version": 1,
        "saved_at": std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs_f64(),
        "tabs": tabs.iter().map(|t| serde_json::json!({
            "uri": t.uri,
            "pinned": t.pinned
        })).collect::<Vec<_>>()
    });
    let tmp = path.with_extension("tmp");
    if let Ok(json) = serde_json::to_string_pretty(&data) {
        let _ = fs::write(&tmp, &json);
        let _ = std::fs::rename(&tmp, &path);
    }
}

pub fn load_session() -> Option<Vec<TabEntry>> {
    let path = data_dir().join(SESSION_PATH_STR);
    if !path.exists() {
        return None;
    }
    let data: serde_json::Value = fs::read_to_string(&path).ok()?.parse().ok()?;
    let tabs = data.get("tabs")?.as_array()?;
    if tabs.is_empty() {
        return None;
    }
    Some(
        tabs.iter()
            .filter_map(|t| {
                Some(TabEntry {
                    uri: t.get("uri")?.as_str()?.to_string(),
                    pinned: t.get("pinned")?.as_bool().unwrap_or(false),
                })
            })
            .collect(),
    )
}
