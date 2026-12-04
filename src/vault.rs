use crate::storage::Downloads;

pub struct Vault {
    store: std::collections::HashMap<String, std::collections::HashMap<String, String>>,
}

impl Vault {
    pub fn new() -> Self {
        Vault {
            store: std::collections::HashMap::new(),
        }
    }

    pub fn save(&mut self, service: &str, account: &str, password: &str) {
        self.store
            .entry(service.to_string())
            .or_default()
            .insert(account.to_string(), password.to_string());
    }

    pub fn get(&self, service: &str, account: &str) -> Option<&str> {
        self.store.get(service)?.get(account).map(|s| s.as_str())
    }

    pub fn delete(&mut self, service: &str, account: &str) {
        if let Some(accounts) = self.store.get_mut(service) {
            accounts.remove(account);
        }
    }

    pub fn available(&self) -> bool {
        false
    }
}

impl Default for Vault {
    fn default() -> Self {
        Self::new()
    }
}

pub fn open_vault() -> Vault {
    Vault::new()
}
