#![cfg(unix)]
use super::{save_config, MountConfig};
use std::fs;
use std::os::unix::fs::{symlink, PermissionsExt};
use std::path::PathBuf;
use std::sync::atomic::{AtomicU64, Ordering};

static NEXT: AtomicU64 = AtomicU64::new(0);
fn temp_dir() -> PathBuf {
    use std::os::unix::fs::DirBuilderExt;
    for _ in 0..1024 {
        let n = NEXT.fetch_add(1, Ordering::Relaxed);
        let dir =
            std::env::temp_dir().join(format!("mn-fs-permissions-{}-{n}", std::process::id()));
        let mut builder = fs::DirBuilder::new();
        builder.mode(0o700);
        match builder.create(&dir) {
            Ok(()) => return dir,
            Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(err) => panic!("cannot create test directory: {err}"),
        }
    }
    panic!("too many existing test directories");
}
fn config(dir: PathBuf) -> MountConfig {
    MountConfig {
        dir,
        api_url: "http://test.invalid".into(),
        api_token: Some("fake-token".into()),
        bank_id: "test-bank".into(),
        interval_seconds: 30,
        writable: false,
    }
}
fn mode(p: &std::path::Path) -> u32 {
    fs::metadata(p).unwrap().permissions().mode() & 0o777
}
#[test]
fn new_control_directory_and_config_are_private_on_creation() {
    let dir = temp_dir();
    let mount = dir.join("mount");
    save_config(&config(mount.clone())).unwrap();
    assert_eq!(mode(&mount.join(".memoranexus-fs")) & 0o077, 0);
    assert_eq!(mode(&mount.join(".memoranexus-fs/config.json")) & 0o177, 0);
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn previously_permissive_config_is_tightened_before_new_token() {
    let dir = temp_dir();
    let control = dir.join(".memoranexus-fs");
    fs::create_dir(&control).unwrap();
    let path = control.join("config.json");
    fs::write(&path, "{}\n").unwrap();
    fs::set_permissions(&path, fs::Permissions::from_mode(0o644)).unwrap();
    save_config(&config(dir.clone())).unwrap();
    assert_eq!(mode(&path), 0o600);
    let value: serde_json::Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
    assert_eq!(value["api_token"], "fake-token");
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn existing_control_directory_permissions_are_not_changed() {
    let dir = temp_dir();
    let control = dir.join(".memoranexus-fs");
    fs::create_dir(&control).unwrap();
    fs::set_permissions(&control, fs::Permissions::from_mode(0o755)).unwrap();
    save_config(&config(dir.clone())).unwrap();
    assert_eq!(mode(&control), 0o755);
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn credential_file_symlink_is_rejected_without_touching_target() {
    let dir = temp_dir();
    let control = dir.join(".memoranexus-fs");
    fs::create_dir(&control).unwrap();
    let target = dir.join("other-file");
    fs::write(&target, "untouched").unwrap();
    symlink(&target, control.join("config.json")).unwrap();
    assert!(save_config(&config(dir.clone())).is_err());
    assert_eq!(fs::read_to_string(&target).unwrap(), "untouched");
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn credential_file_with_extra_hardlink_is_rejected_without_touching_target() {
    let dir = temp_dir();
    let control = dir.join(".memoranexus-fs");
    fs::create_dir(&control).unwrap();
    let target = dir.join("other-file");
    fs::write(&target, "untouched").unwrap();
    fs::hard_link(&target, control.join("config.json")).unwrap();
    assert!(save_config(&config(dir.clone())).is_err());
    assert_eq!(fs::read_to_string(&target).unwrap(), "untouched");
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn control_directory_symlink_is_rejected_without_touching_target() {
    let dir = temp_dir();
    let mount = dir.join("mount");
    let other = dir.join("other-dir");
    fs::create_dir(&mount).unwrap();
    fs::create_dir(&other).unwrap();
    symlink(&other, mount.join(".memoranexus-fs")).unwrap();
    assert!(save_config(&config(mount)).is_err());
    assert!(!other.join("config.json").exists());
    fs::remove_dir_all(dir).unwrap();
}
#[test]
fn fifo_config_is_rejected_without_blocking() {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;
    let dir = temp_dir();
    let control = dir.join(".memoranexus-fs");
    fs::create_dir(&control).unwrap();
    let path = control.join("config.json");
    let name = CString::new(path.as_os_str().as_bytes()).unwrap();
    assert_eq!(unsafe { libc::mkfifo(name.as_ptr(), 0o600) }, 0);
    assert!(save_config(&config(dir.clone())).is_err());
    fs::remove_dir_all(dir).unwrap();
}
