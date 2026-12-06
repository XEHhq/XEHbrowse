// Port of Search's Session.swift — what was open last time.
// A list of addresses and their names, and which one you were looking at.
// Stored as JSON under XDG data dir.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::PathBuf;
use uuid::Uuid;

/// One tab in the session file.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Entry {
    pub url: String,
    pub title: String,
    /// A pin's own page, the one it was pinned at.
    pub pin: Option<String>,
    /// The name you gave the tab, when you gave it one.
    pub name: Option<String>,
    /// The group this ordinary tab belongs to, if any.
    pub group_id: Option<Uuid>,
    /// A pin's identity, the same in every window.
    pub pin_id: Option<Uuid>,
    /// When you last left the tab.
    pub touched: Option<f64>,
    /// When it was last let go of.
    pub let_go: Option<f64>,
    /// A pin kept as a row. Nil for a square.
    pub listed: Option<bool>,
    /// Silenced by hand from the tab's speaker or menu.
    pub muted: bool,
    /// An open tab's identity, the same in every window.
    pub twin_id: Option<Uuid>,
    /// The id of the tab this entry is, while it sits in a small window.
    pub lifted: Option<Uuid>,
    /// A pin never looked at.
    pub unseen: Option<bool>,
}

/// The whole session for one space.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Shape {
    pub tabs: Vec<Entry>,
    /// Index into `tabs` of the active tab.
    pub active: i32,
    /// Tab groups, if any.
    pub groups: Option<Vec<TabGroup>>,
    /// Split view pairs, by index into `tabs`.
    pub splits: Vec<Split>,
}

/// A tab group.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct TabGroup {
    pub id: Uuid,
    pub name: String,
}

/// A split view pair, its pages by their place in `tabs`.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Split {
    pub tabs: Vec<i32>,
    pub axis: SplitAxis,
    pub sizes: Vec<f64>,
    /// The page last focused, by its place in `tabs`.
    pub focused: Option<i32>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub enum SplitAxis {
    Horizontal,
    Vertical,
}

pub struct Session {
    path: PathBuf,
}

impl Session {
    pub fn new() -> Self {
        let path = Self::default_path();
        Session { path }
    }

    fn default_path() -> PathBuf {
        let data_dir = std::env::var("XDG_DATA_HOME")
            .ok()
            .map(PathBuf::from)
            .unwrap_or_else(|| {
                std::env::var("HOME")
                    .ok()
                    .map(PathBuf::from)
                    .unwrap_or_default()
                    .join(".local/share")
            });
        let dir = data_dir.join("xeHbrowse");
        let _ = std::fs::create_dir_all(&dir);
        dir.join("session.json")
    }

    /// Read the session from disk. Returns an empty shape if nothing saved.
    pub fn read(&self) -> Shape {
        match std::fs::read_to_string(&self.path) {
            Ok(text) => match serde_json::from_str::<Shape>(&text) {
                Ok(shape) => shape,
                Err(_) => Shape::default(),
            },
            Err(_) => Shape::default(),
        }
    }

    /// Write the session to disk.
    pub fn write(&self, shape: &Shape) -> bool {
        match serde_json::to_string_pretty(shape) {
            Ok(text) => std::fs::write(&self.path, text).is_ok(),
            Err(_) => false,
        }
    }

    /// A fresh start: keep only pinned, named, or grouped tabs. Everything
    /// else is dropped — but nothing is lost, because history has it.
    pub fn fresh(shape: &Shape) -> Shape {
        let grouped: Vec<Uuid> = shape
            .groups
            .as_ref()
            .map(|gs| gs.iter().map(|g| g.id).collect())
            .unwrap_or_default();
        let grouped_set: std::collections::HashSet<Uuid> = grouped.into_iter().collect();

        let mut tabs: Vec<Entry> = Vec::new();
        for entry in &shape.tabs {
            let kept = entry.pin.is_some()
                || entry.name.is_some()
                || entry
                    .group_id
                    .map(|gid| grouped_set.contains(&gid))
                    .unwrap_or(false);
            if kept {
                tabs.push(entry.clone());
            }
        }

        let kept_groups = shape
            .groups
            .as_ref()
            .filter(|_| !tabs.is_empty())
            .and_then(|gs| {
                let kept: Vec<TabGroup> = gs
                    .iter()
                    .filter(|g| tabs.iter().any(|t| t.group_id == Some(g.id)))
                    .cloned()
                    .collect();
                if kept.is_empty() {
                    None
                } else {
                    Some(kept)
                }
            });

        let splits = shape
            .splits
            .iter()
            .filter_map(|pair| {
                let mut moved: Vec<i32> = Vec::new();
                for &idx in &pair.tabs {
                    if let Some(new_idx) = shape
                        .tabs
                        .iter()
                        .position(|t| t.url == shape.tabs[idx as usize].url)
                    {
                        moved.push(new_idx as i32);
                    } else {
                        return None;
                    }
                }
                if moved.len() != pair.tabs.len() {
                    return None;
                }
                let focused = pair.focused.and_then(|f| {
                    shape
                        .tabs
                        .iter()
                        .position(|t| t.url == shape.tabs[f as usize].url)
                        .map(|p| p as i32)
                });
                Some(Split {
                    tabs: moved,
                    axis: pair.axis.clone(),
                    sizes: pair.sizes.clone(),
                    focused,
                })
            })
            .collect();

        Shape {
            tabs,
            active: -1,
            groups: kept_groups,
            splits,
        }
    }
}

impl Default for Session {
    fn default() -> Self {
        Self::new()
    }
}

impl Default for Shape {
    fn default() -> Self {
        Shape {
            tabs: Vec::new(),
            active: 0,
            groups: None,
            splits: Vec::new(),
        }
    }
}

impl Default for SplitAxis {
    fn default() -> Self {
        SplitAxis::Horizontal
    }
}
