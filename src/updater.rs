use reqwest::blocking::Client;

pub const UPDATE_INTERVAL_SECONDS: u64 = 24 * 60 * 60;

const GITHUB_API_RELEASES: &str = "https://api.github.com/repos/XEHhq/XEHbrowse/releases/latest";

pub struct Updater {
    current_version: String,
    available_version: Option<String>,
    release_url: Option<String>,
    checked_at: f64,
    check_due: bool,
    last_result: Option<(String, String)>,
}

impl Updater {
    pub fn new(current_version: &str, check_now: bool) -> Self {
        Updater {
            current_version: current_version.to_string(),
            available_version: None,
            release_url: None,
            checked_at: 0.0,
            check_due: check_now,
            last_result: None,
        }
    }

    pub fn due(&self) -> bool {
        self.check_due
            || std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs_f64()
                - self.checked_at
                > UPDATE_INTERVAL_SECONDS as f64
    }

    pub fn check(&mut self) -> Option<(String, String)> {
        if !self.due() {
            return self.last_result.clone();
        }
        self.checked_at = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs_f64();
        self.check_due = false;
        self.last_result = self._fetch_latest();
        self.last_result.clone()
    }

    fn _fetch_latest(&mut self) -> Option<(String, String)> {
        let client = Client::new();
        let resp = client
            .get(GITHUB_API_RELEASES)
            .timeout(std::time::Duration::from_secs(15))
            .send()
            .ok()?;
        if !resp.status().is_success() {
            return None;
        }
        let data: serde_json::Value = resp.json().ok()?;
        let tag = data.get("tag_name")?.as_str()?.to_string();
        let version = tag.trim_start_matches('v').to_string();
        let html_url = data.get("html_url")?.as_str()?.to_string();
        if is_newer(&version, &self.current_version) {
            self.available_version = Some(version.clone());
            self.release_url = Some(html_url.clone());
            Some((version, html_url))
        } else {
            None
        }
    }

    pub fn has_update(&mut self) -> bool {
        self.check().is_some()
    }

    pub fn available_version(&self) -> Option<&str> {
        self.available_version.as_deref()
    }

    pub fn release_url(&self) -> Option<&str> {
        self.release_url.as_deref()
    }
}

fn _version_tuple(version: &str) -> Vec<u32> {
    version.split('.').filter_map(|p| p.parse().ok()).collect()
}

fn is_newer(candidate: &str, current: &str) -> bool {
    let c = _version_tuple(candidate);
    let cur = _version_tuple(current);
    c > cur
}
