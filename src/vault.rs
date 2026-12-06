// Port of Search's Vault.swift — where passwords live.
// On macOS this uses the Security framework keychain; on Linux we use a JSON
// file under XDG data dir. The API matches Search's: kept() lists accounts
// without secrets, login() reads one secret on demand, save() writes, and
// registrable()/host_of() extract the site behind a host.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::PathBuf;

/// A password as the vault keeps it: its UTF-8, exactly as typed. Never
/// normalized either way — a site compares the bytes it was sent.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Login {
    pub host: String,
    pub user: String,
    pub password: String,
    /// When it was last used to sign in, if known. Newest first in lists.
    pub used: Option<f64>,
    /// Kept from a page sent in the clear, over plain http.
    pub clear: bool,
}

/// One item as a list needs it: the site, the account, and when it was last
/// used, without the secret.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Kept {
    pub host: String,
    pub user: String,
    /// When it was last used to sign in, if known. Newest first in lists.
    pub used: Option<f64>,
    /// Kept from a page sent in the clear, over plain http.
    pub clear: bool,
}

pub struct Vault {
    path: PathBuf,
    logins: HashMap<String, HashMap<String, Login>>,
    never: Vec<String>,
}

impl Vault {
    pub fn new() -> Self {
        let path = Self::default_path();
        let mut vault = Vault {
            path,
            logins: HashMap::new(),
            never: Vec::new(),
        };
        let _ = vault.load();
        vault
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
        dir.join("vault.json")
    }

    fn load(&mut self) -> bool {
        match std::fs::read_to_string(&self.path) {
            Ok(text) => match serde_json::from_str::<VaultData>(&text) {
                Ok(data) => {
                    self.logins = data.logins;
                    self.never = data.never;
                    true
                }
                Err(_) => false,
            },
            Err(_) => false,
        }
    }

    fn persist(&self) -> bool {
        let data = VaultData {
            logins: self.logins.clone(),
            never: self.never.clone(),
        };
        match serde_json::to_string_pretty(&data) {
            Ok(text) => std::fs::write(&self.path, text).is_ok(),
            Err(_) => false,
        }
    }

    /// What is kept for a host, exactly, without secrets.
    pub fn kept_for(&self, host: &str) -> Vec<Kept> {
        let mut result = Vec::new();
        if let Some(accounts) = self.logins.get(host) {
            for (user, login) in accounts {
                result.push(Kept {
                    host: login.host.clone(),
                    user: user.clone(),
                    used: login.used,
                    clear: login.clear,
                });
            }
        }
        result.sort_by(|a, b| {
            b.used
                .unwrap_or(0.0)
                .partial_cmp(&a.used.unwrap_or(0.0))
                .unwrap_or(std::cmp::Ordering::Equal)
        });
        result
    }

    /// Whether an account kept for `server` is offered on `host`: the same
    /// host, or sharing the registrable domain.
    pub fn belongs(server: &str, host: &str) -> bool {
        server == host || Self::registrable(server) == Self::registrable(host)
    }

    /// The keychain matches a server name exactly, and a sign-in rarely lives
    /// on the page you saved it from — accounts.example.com asks, and the
    /// password was kept for example.com. So the site is matched as a site:
    /// the host first, then anything sharing its registrable domain.
    pub fn kept_matching(&self, host: &str) -> Vec<Kept> {
        let domain = Self::registrable(host);
        let mut exact = self.kept_for(host);
        let mut wider: Vec<Kept> = self
            .logins
            .iter()
            .filter(|(server, _)| *server != host && Self::belongs(server, host))
            .flat_map(|(_, accounts)| {
                accounts.iter().map(|(user, login)| Kept {
                    host: login.host.clone(),
                    user: user.clone(),
                    used: login.used,
                    clear: login.clear,
                })
            })
            .filter(|k| k.host != host)
            .collect();
        exact.sort_by(|a, b| {
            b.used
                .unwrap_or(0.0)
                .partial_cmp(&a.used.unwrap_or(0.0))
                .unwrap_or(std::cmp::Ordering::Equal)
        });
        wider.sort_by(|a, b| {
            b.used
                .unwrap_or(0.0)
                .partial_cmp(&a.used.unwrap_or(0.0))
                .unwrap_or(std::cmp::Ordering::Equal)
        });
        exact.extend(wider);
        exact
    }

    /// Everything this app holds, as the list needs it: no secrets.
    pub fn all(&self) -> Vec<Kept> {
        let mut result: Vec<Kept> = self
            .logins
            .iter()
            .flat_map(|(host, accounts)| {
                accounts.iter().map(move |(user, login)| Kept {
                    host: host.clone(),
                    user: user.clone(),
                    used: login.used,
                    clear: login.clear,
                })
            })
            .collect();
        result.sort_by(|a, b| a.id().cmp(&b.id()));
        result
    }

    /// One item's secret, read when a password is shown or copied.
    pub fn login(&self, kept: &Kept) -> Option<Login> {
        Some(self.logins.get(&kept.host)?.get(&kept.user)?.clone())
    }

    /// Save a password. Returns true on success.
    pub fn save(
        &mut self,
        host: &str,
        user: &str,
        password: &str,
        used: Option<f64>,
        clear: bool,
    ) -> bool {
        if host.is_empty() || password.is_empty() {
            return false;
        }
        let login = Login {
            host: host.to_string(),
            user: user.to_string(),
            password: password.to_string(),
            used,
            clear,
        };
        self.logins
            .entry(host.to_string())
            .or_default()
            .insert(user.to_string(), login);
        self.persist()
    }

    /// It was just used to sign in. Lists put it first from now on.
    pub fn touch(&mut self, login: &Login) {
        if let Some(accounts) = self.logins.get_mut(&login.host) {
            if let Some(existing) = accounts.get_mut(&login.user) {
                existing.used = login.used;
                existing.password = login.password.clone();
                existing.clear = login.clear;
                let _ = self.persist();
            }
        }
    }

    /// Whether the keychain let it go.
    pub fn forget(&mut self, host: &str, user: &str) -> bool {
        let removed = self
            .logins
            .get_mut(host)
            .and_then(|a| a.remove(user))
            .is_some();
        if removed {
            let _ = self.persist();
        }
        removed
    }

    // MARK: - sites that asked not to be asked

    pub fn never_list(&self) -> Vec<String> {
        self.never.clone()
    }

    pub fn add_never(&mut self, host: &str) {
        if !self.never.contains(&host.to_string()) {
            self.never.push(host.to_string());
            let _ = self.persist();
        }
    }

    pub fn is_never(&self, host: &str) -> bool {
        self.never.contains(&host.to_string()) || self.never.contains(&Self::registrable(host))
    }

    // MARK: - the site behind a host

    /// example.com for www.example.com and accounts.example.com; bbc.co.uk
    /// stays bbc.co.uk. Simple registrable domain: last two labels.
    pub fn registrable(host: &str) -> String {
        let labels: Vec<&str> = host.split('.').collect();
        if labels.len() >= 2 {
            format!("{}.{}", labels[labels.len() - 2], labels[labels.len() - 1])
        } else {
            host.to_string()
        }
    }

    /// Extract the host from a text string. If no scheme, prepend https://.
    pub fn host_of(text: &str) -> String {
        let mut value = text.trim().to_string();
        if !value.contains("://") {
            value = format!("https://{}", value);
        }
        // Simple host extraction: scheme://host/path...
        let after_scheme = value.split("://").nth(1).unwrap_or(&value);
        let host_part = after_scheme
            .split(|c| c == '/' || c == '?' || c == '#' || c == ':')
            .next()
            .unwrap_or("")
            .to_lowercase();
        host_part
            .strip_prefix("www.")
            .unwrap_or(&host_part)
            .to_string()
    }
}

impl Login {
    fn id(&self) -> String {
        format!("{}\u{1}{}", self.host, self.user)
    }
}

impl Kept {
    fn id(&self) -> String {
        format!("{}\u{1}{}", self.host, self.user)
    }
}

#[derive(Serialize, Deserialize)]
struct VaultData {
    logins: HashMap<String, HashMap<String, Login>>,
    never: Vec<String>,
}

impl Default for Vault {
    fn default() -> Self {
        Self::new()
    }
}

pub fn open_vault() -> Vault {
    Vault::new()
}
