use crate::browser::BrowserWindow;
use gtk::Paned;
use webkit2gtk::WebView;

pub struct SplitView {
    paned: Paned,
    left: WebView,
    right: WebView,
    on_merge_back: Option<Box<dyn Fn()>>,
}

impl SplitView {
    pub fn new(on_merge_back: impl Fn() + 'static, left_uri: &str, right_uri: &str) -> Self {
        let paned = Paned::builder()
            .orientation(gtk::Orientation::Horizontal)
            .wide_handle(true)
            .build();

        let left = WebView::new();
        left.set_hexpand(true);
        left.set_vexpand(true);
        left.load_uri(left_uri);

        let right = WebView::new();
        right.set_hexpand(true);
        right.set_vexpand(true);
        right.load_uri(right_uri);

        paned.set_start_child(Some(&left));
        paned.set_end_child(Some(&right));

        SplitView {
            paned,
            left,
            right,
            on_merge_back: Some(Box::new(on_merge_back)),
        }
    }

    pub fn paned(&self) -> &Paned {
        &self.paned
    }

    pub fn set_left_uri(&mut self, uri: &str) {
        self.left.load_uri(uri);
    }

    pub fn set_right_uri(&mut self, uri: &str) {
        self.right.load_uri(uri);
    }

    pub fn left_uri(&self) -> Option<String> {
        self.left.uri()
    }

    pub fn right_uri(&self) -> Option<String> {
        self.right.uri()
    }
}
