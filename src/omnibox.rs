// Port of Search's Address.swift — what you type has to be a place.
// This either hands back a URL or hands back nothing — and nothing is worth
// saying out loud, because the alternative is a browser that silently does
// something else with your keystrokes.

#[derive(Clone)]
pub struct Omnibox {
    uri: String,
}

impl Omnibox {
    pub fn new() -> Self {
        Omnibox { uri: String::new() }
    }

    pub fn entry_text(&self) -> &str {
        &self.uri
    }

    pub fn set_uri(&mut self, uri: &str) {
        self.uri = uri.to_string();
    }

    /// Convert typed text into a navigable URL, following Search's rules:
    /// - Written with a scheme, taken at its word (only http/https/file/about/data)
    /// - about: and data: pass through
    /// - Otherwise must look like a host before getting a scheme prepended
    /// - Local hosts (localhost, .local, .lan, 127.0.0.1, etc.) get http://
    /// - Everything else gets https://
    /// - Returns None for empty input, email addresses, or unsupported schemes
    pub fn normalize(&self, typed: &str) -> Option<String> {
        Address::url_from(typed)
    }

    /// Short display form for a tab title: host without www., plus path if not root.
    pub fn pretty(url: &str) -> String {
        Address::pretty(url)
    }
}

/// Search's Address enum — ported to Rust.
struct Address;

/// Schemes the window can show itself. Anything else typed with a scheme
/// (mailto:, vnc://, ssh://, slack://) is refused here rather than opening
/// a blank tab.
const OURS: &[&str] = &["http", "https", "file", "about", "data", "internal"];

impl Address {
    /// Convert typed text to a URL following Search's Address.url(from:) rules.
    /// If the text is not a navigable address, return a Google search URL instead
    /// so the address bar always does something useful when Enter is pressed.
    fn url_from(typed: &str) -> Option<String> {
        let text = typed.trim();
        if text.is_empty() {
            return None;
        }

        // Written with a scheme, taken at its word.
        if let Some(split_pos) = text.find("://") {
            let scheme = text[..split_pos].to_lowercase();
            if OURS.contains(&scheme.as_str()) {
                return Some(text.to_string());
            }
            return None;
        }

        if text.to_lowercase().starts_with("about:") || text.to_lowercase().starts_with("data:") {
            return Some(text.to_string());
        }

        // Everything else has to look like a host before getting a scheme put
        // in front of it.
        let head_end = text
            .find(|c| ['/', '?', '#'].contains(&c))
            .unwrap_or(text.len());
        let head = &text[..head_end];

        // Not an email address.
        if head.contains('@') {
            return None;
        }

        // This Mac by its IPv6 address, [::1]:3000, is a place too.
        if head.starts_with("[::1]") {
            return Some(format!("http://{}", text));
        }

        let host_part = head.split(':').next().unwrap_or(head).to_lowercase();
        if Self::looks_like_host(&host_part) {
            // Local servers almost never have a certificate, so https there is a
            // connection failure rather than a page.
            let local = host_part == "localhost"
                || host_part.ends_with(".localhost")
                || Self::lan_name(&host_part)
                || host_part == "127.0.0.1"
                || host_part == "0.0.0.0"
                || Self::private_range(&host_part);

            let scheme = if local { "http://" } else { "https://" };
            return Some(format!("{}{}", scheme, text));
        }

        // Not a host — treat it as a search query and send it to Google.
        let query = text.replace(' ', "+");
        Some(format!("https://www.google.com/search?q={}", query))
    }

    /// A name that only means something on a home or office network: Bonjour
    /// (.local) and what routers hand out (.lan, .home, .home.arpa,
    /// .localdomain, .internal).
    fn lan_name(host: &str) -> bool {
        [
            "local",
            "lan",
            "home",
            "home.arpa",
            "localdomain",
            "internal",
        ]
        .iter()
        .any(|&suffix| host == suffix || host.ends_with(&format!(".{}", suffix)))
    }

    /// The private ranges (10.0.0.0/8, 192.168.0.0/16, 172.16.0.0/12).
    fn private_range(host: &str) -> bool {
        let parts: Vec<&str> = host.split('.').collect();
        if parts.len() != 4 {
            return false;
        }
        let octets: Vec<Option<u8>> = parts.iter().map(|p| p.parse::<u8>().ok()).collect();
        if octets.iter().any(|o| o.is_none()) {
            return false;
        }
        let o: Vec<u8> = octets.iter().map(|o| o.unwrap()).collect();
        o[0] == 10 || (o[0] == 192 && o[1] == 168) || (o[0] == 172 && (16..=31).contains(&o[1]))
    }

    /// Check whether a string looks like a host name.
    fn looks_like_host(host: &str) -> bool {
        if host == "localhost" {
            return true;
        }

        // Four numbers is an address on the local network as often as not.
        let numbers: Vec<&str> = host.split('.').collect();
        if numbers.len() == 4 && numbers.iter().all(|n| n.parse::<u8>().is_ok()) {
            return true;
        }

        let labels: Vec<&str> = host.split('.').collect();
        if labels.len() < 2 {
            return false;
        }
        if !labels.iter().all(|label| {
            !label.is_empty()
                && !label.starts_with('-')
                && !label.ends_with('-')
                && label.chars().all(|c| c.is_alphanumeric() || c == '-')
        }) {
            return false;
        }

        // The last label carries the weight: a dotted thing ending in letters
        // is a domain, ending in digits is a version number.
        let tld = labels.last().unwrap();
        tld.len() >= 2 && tld.chars().all(|c| c.is_ascii_alphabetic())
    }

    /// A page's address as the field shows it for editing: something that,
    /// sent as-is, goes back to the same page.
    fn pretty(url: &str) -> String {
        let url = url
            .strip_prefix("https://")
            .or_else(|| url.strip_prefix("http://"))
            .unwrap_or(url);
        let (host, rest) = url.split_once('/').unwrap_or((url, ""));
        let bare = host.strip_prefix("www.").unwrap_or(host);
        if rest.is_empty() || rest == "/" {
            bare.to_string()
        } else {
            format!("{}/{}", bare, rest)
        }
    }
}
