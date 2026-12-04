use crate::storage::Downloads;
use gtk::Box;
use gtk::ListBox;
use gtk::ListBoxRow;
use gtk::Label;
use gtk::ScrolledWindow;
use gtk::Separator;
use pango::EllipsizeMode;

pub struct DownloadsPanel {
    root_box: Box,
    list_box: ListBox,
    downloads: Downloads,
}

impl DownloadsPanel {
    pub fn new(downloads: Downloads) -> Self {
        let root_box = Box::builder()
            .orientation(gtk::Orientation::Vertical)
            .margin_top(6)
            .margin_start(6)
            .margin_end(6)
            .margin_bottom(6)
            .spacing(0)
            .build();

        let label = Label::new(Some("Downloads"));
        label.set_xalign(0.0);
        label.set_hexpand(true);
        label.set_margin_bottom(4);
        root_box.append(&label);

        let scrolled = ScrolledWindow::builder()
            .hexpand(true)
            .vexpand(true)
            .min_content_height(260)
            .build();
        root_box.append(&scrolled);

        let list_box = ListBox::builder()
            .selection_mode(gtk::SelectionMode::None)
            .build();
        scrolled.set_child(Some(&list_box));

        let downloads_panel = DownloadsPanel {
            root_box,
            list_box,
            downloads,
        };
        downloads_panel.refresh();
        downloads_panel
    }

    pub fn widget(&self) -> &Box {
        &self.root_box
    }

    pub fn refresh(&self) {
        for child in self.list_box.children() {
            self.list_box.remove(&child);
        }
        for d in self.downloads.all().iter().rev() {
            let row = ListBoxRow::new();
            let row_box = Box::builder()
                .orientation(gtk::Orientation::Horizontal)
                .margin_top(4)
                .margin_bottom(4)
                .margin_start(6)
                .margin_end(6)
                .build();
            let info = Box::builder()
                .orientation(gtk::Orientation::Vertical)
                .hexpand(true)
                .build();
            let name = Label::new(Some(&d.uri));
            name.set_xalign(0.0);
            name.set_ellipsize(EllipsizeMode::End);
            let meta = Label::new(&format!("{}  ·  {}", d.path, d.state));
            meta.set_xalign(0.0);
            meta.set_margin_top(2);
            meta.add_css_class("caption");
            info.append(&name);
            info.append(&meta);
            row_box.append(&info);
            row.set_child(Some(&row_box));
            self.list_box.append(&row);
        }
        self.list_box.show();
    }
}
