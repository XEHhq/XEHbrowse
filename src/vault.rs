pub struct Vault;

impl Vault {
    pub fn new() -> Self {
        Vault
    }

    pub fn save(&mut self, _service: &str, _account: &str, _password: &str) {}
    pub fn get(&self, _service: &str, _account: &str) -> Option<String> {
        None
    }
    pub fn delete(&mut self, _service: &str, _account: &str) {}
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
