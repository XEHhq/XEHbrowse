# ADR-001: Port XEHbrowse from Python/GTK4 to Rust/GTK4+WebKitGTK

**Status:** Accepted
**Date:** 2026-12-04
**Deciders:** bitzzzdev (XEHhq)

## Context

XEHbrowse is currently implemented in Python using PyGObject bindings to GTK4 and WebKitGTK. The user wants a lightweight, fast native Linux browser. Python has startup overhead and a Global Interpreter Lock that limits concurrency. Rust offers native performance, memory safety, and first-class GTK/WebKit bindings via the gtk-rs ecosystem. The user specifically requested a Rust port while keeping the minimal modern UI and every Search feature intact.

## Decision

Rewrite XEHbrowse from Python to Rust using the gtk-rs ecosystem crates (`gtk4`, `webkit2gtk`, `gdk4`, `pango`, `gio`). Use Serde for JSON storage, reqwest for HTTP updates, and keep the same feature set: tabs, omnibox, reading mode, ad blocker, theme, picture-in-picture, split view, passwords (Secret Service), bookmarks/history/downloads, auto-updater, session restore, keep-awake, extensions scaffolding, favicon cache, spaces.

## Options considered

### Option A: Keep Python (status quo)

| Dimension | Assessment |
|---|---|
| Complexity | Low - no porting work |
| Cost | Zero implementation cost |
| Scalability | Medium - Python GIL limits concurrent rendering work |
| Team familiarity | High - codebase is already Python |

**Pros:** No porting risk, immediate availability
**Cons:** Python startup overhead, GIL contention, higher memory usage, not native code

### Option B: Port to Rust (chosen)

| Dimension | Assessment |
|---|---|
| Complexity | High - full rewrite of ~20 Python modules into Rust |
| Cost | High implementation effort |
| Scalability | High - native code, no GIL, efficient memory use |
| Team familiarity | Low - Rust is new to this codebase |

**Pros:** Native performance, fast startup, memory safety, single binary distribution, no Python dependency for end users
**Cons:** Significant implementation effort, learning curve for Rust GTK bindings

### Option C: Rewrite in C++

| Dimension | Assessment |
|---|---|
| Complexity | Very high - manual memory management, complex GTK C bindings |
| Cost | Very high |
| Scalability | High - native code |
| Team familiarity | Low |

**Pros:** Native performance
**Cons:** Manual memory management risk, no safety guarantees, more complex than Rust GTK bindings

## Trade-off analysis

Rust was chosen because it offers native performance with memory safety guarantees that C++ lacks. The gtk-rs ecosystem provides idiomatic Rust bindings to GTK4 and WebKitGTK. The rewrite effort is significant but one-time; the resulting binary is self-contained and faster than the Python version. The decision to keep every Search feature intact means no feature loss during the port.

## Consequences

- What becomes easier: Native binary distribution, faster startup, lower memory usage, no Python dependency for users
- What becomes harder: Initial implementation effort, Rust learning curve for GTK bindings
- What to revisit: After the initial port, evaluate whether to add more Chrome extension support (WebKit extension engine access from Rust is limited)

## Action items

1. [ ] Create ADR-001 (done)
2. [ ] Create Rust Cargo project structure
3. [ ] Port tabs, omnibox, reader, shield, theme, storage, vault modules
4. [ ] Port browser window, split view, picture-in-picture, downloads panel
5. [ ] Port spaces, session restore, keep-awake, extensions, favicon store
6. [ ] Write Rust unit tests for all non-GUI modules
7. [ ] Update CI/CD workflow for Rust cross-compilation (ARM64, AMD64, x86)
8. [ ] Update installer script for Rust binaries
9. [ ] Update README and CHANGELOG
10. [ ] Push through dev -> pre-prod -> prod with CI green at each step
