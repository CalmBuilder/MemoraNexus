use super::{resolve_config, Baseline, ConfigOverrides};
use std::fs;
use std::path::PathBuf;
use std::sync::atomic::{AtomicU64, Ordering};

static NEXT: AtomicU64 = AtomicU64::new(0);

fn fresh_dir(prefix: &str, counter: &AtomicU64) -> PathBuf {
    for _ in 0..1024 {
        let n = counter.fetch_add(1, Ordering::Relaxed);
        let dir = std::env::temp_dir().join(format!("{prefix}-{}-{n}", std::process::id()));
        let mut builder = fs::DirBuilder::new();
        #[cfg(unix)]
        {
            use std::os::unix::fs::DirBuilderExt;
            builder.mode(0o700);
        }
        match builder.create(&dir) {
            Ok(()) => return dir,
            Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(err) => panic!("cannot create test directory: {err}"),
        }
    }
    panic!("too many existing test directories");
}

#[test]
fn temporary_directory_collision_preserves_existing_content() {
    let counter = AtomicU64::new(0);
    let first = fresh_dir("mn-fs-url-collision", &counter);
    let sentinel = first.join("do-not-touch");
    fs::write(&sentinel, "synthetic sentinel").unwrap();
    counter.store(0, Ordering::Relaxed);
    let second = fresh_dir("mn-fs-url-collision", &counter);
    assert_ne!(first, second);
    assert_eq!(fs::read_to_string(&sentinel).unwrap(), "synthetic sentinel");
    fs::remove_dir_all(second).unwrap();
    fs::remove_dir_all(first).unwrap();
}

fn case(
    saved_url: Option<&str>,
    saved_token: Option<&str>,
    override_url: Option<&str>,
    override_token: Option<&str>,
    base_url: &str,
    base_token: Option<&str>,
) -> (PathBuf, String, Option<String>) {
    let dir = fresh_dir("mn-fs-url-case", &NEXT);
    fs::create_dir(dir.join(".memoranexus-fs")).unwrap();
    let mut json = serde_json::json!({"bank_id":"test-bank"});
    if let Some(url) = saved_url {
        json["api_url"] = url.into();
    }
    if let Some(token) = saved_token {
        json["api_token"] = token.into();
    }
    fs::write(
        dir.join(".memoranexus-fs/config.json"),
        serde_json::to_vec(&json).unwrap(),
    )
    .unwrap();
    let opts = ConfigOverrides {
        dir: Some(dir.to_string_lossy().into_owned()),
        bank_id: Some("test-bank".into()),
        api_url: override_url.map(str::to_owned),
        api_token: override_token.map(str::to_owned),
        ..Default::default()
    };
    let baseline = Baseline {
        api_url: base_url.into(),
        api_key: base_token.map(str::to_owned),
    };
    let resolved = resolve_config(&opts, &baseline, true).unwrap();
    (dir, resolved.api_url, resolved.api_token)
}
fn check(
    saved_url: Option<&str>,
    saved_token: Option<&str>,
    override_url: Option<&str>,
    override_token: Option<&str>,
    base_url: &str,
    base_token: Option<&str>,
    expected_url: &str,
    expected_token: Option<&str>,
) {
    let (dir, url, token) = case(
        saved_url,
        saved_token,
        override_url,
        override_token,
        base_url,
        base_token,
    );
    assert_eq!(url, expected_url);
    assert_eq!(token.as_deref(), expected_token);
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn override_url_does_not_carry_foreign_saved_token() {
    check(
        Some("http://a.invalid"),
        Some("fake-a"),
        Some("http://b.invalid"),
        None,
        "http://c.invalid",
        Some("fake-c"),
        "http://b.invalid",
        None,
    )
}
#[test]
fn saved_url_does_not_carry_foreign_baseline_token() {
    check(
        Some("http://a.invalid"),
        None,
        None,
        None,
        "http://b.invalid",
        Some("fake-b"),
        "http://a.invalid",
        None,
    )
}
#[test]
fn explicit_token_remains_authoritative() {
    check(
        Some("http://a.invalid"),
        Some("fake-a"),
        Some("http://b.invalid"),
        Some("explicit"),
        "http://c.invalid",
        Some("fake-c"),
        "http://b.invalid",
        Some("explicit"),
    )
}
#[test]
fn same_saved_endpoint_keeps_saved_token() {
    check(
        Some("http://a.invalid"),
        Some("fake-a"),
        None,
        None,
        "http://b.invalid",
        Some("fake-b"),
        "http://a.invalid",
        Some("fake-a"),
    )
}
#[test]
fn same_baseline_endpoint_keeps_baseline_token() {
    check(
        None,
        None,
        None,
        None,
        "http://b.invalid",
        Some("fake-b"),
        "http://b.invalid",
        Some("fake-b"),
    )
}
#[test]
fn override_matching_baseline_can_use_baseline_token() {
    check(
        Some("http://a.invalid"),
        Some("fake-a"),
        Some("http://b.invalid"),
        None,
        "http://b.invalid",
        Some("fake-b"),
        "http://b.invalid",
        Some("fake-b"),
    )
}
#[test]
fn trailing_slashes_match_client_normalization() {
    check(
        Some("http://a.invalid///"),
        Some("fake-a"),
        Some("http://a.invalid/"),
        None,
        "http://b.invalid",
        None,
        "http://a.invalid",
        Some("fake-a"),
    )
}
#[test]
fn same_address_saved_token_has_precedence() {
    check(
        Some("http://a.invalid"),
        Some("fake-a"),
        None,
        None,
        "http://a.invalid/",
        Some("fake-b"),
        "http://a.invalid",
        Some("fake-a"),
    )
}
#[test]
fn legacy_unbound_saved_token_is_not_reused() {
    check(
        None,
        Some("fake-a"),
        None,
        None,
        "http://b.invalid",
        Some("fake-b"),
        "http://b.invalid",
        Some("fake-b"),
    )
}
#[test]
fn scheme_port_and_path_differences_are_distinct() {
    for url in [
        "https://a.invalid",
        "http://a.invalid:8080",
        "http://a.invalid/api",
        "http://A.invalid",
    ] {
        check(
            Some("http://a.invalid"),
            Some("fake-a"),
            Some(url),
            None,
            "http://b.invalid",
            None,
            url,
            None,
        )
    }
}
