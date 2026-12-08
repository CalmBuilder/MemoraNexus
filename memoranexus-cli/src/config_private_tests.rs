#![cfg(unix)]
use super::{load_profile_from_dir, save_profile_to_dir, save_shared_config_to_dir};
use std::fs;
use std::os::unix::fs::{symlink, DirBuilderExt, PermissionsExt};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

static NEXT: AtomicU64 = AtomicU64::new(0);
fn fresh_dir() -> PathBuf {
    for _ in 0..1024 {
        let n = NEXT.fetch_add(1, Ordering::Relaxed);
        let dir =
            std::env::temp_dir().join(format!("mn-cli-config-security-{}-{n}", std::process::id()));
        let mut builder = fs::DirBuilder::new();
        builder.mode(0o700);
        match builder.create(&dir) {
            Ok(()) => return dir,
            Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(err) => panic!("cannot create isolated test directory: {err}"),
        }
    }
    panic!("too many existing temporary directories");
}
fn mode(path: &Path) -> u32 {
    fs::metadata(path).unwrap().permissions().mode() & 0o777
}
fn save(dir: &Path, profile: bool) -> anyhow::Result<PathBuf> {
    if profile {
        save_profile_to_dir(dir, "example", "https://test.invalid", Some("fake-key"))
    } else {
        save_shared_config_to_dir(dir, "https://test.invalid", Some("fake-key"))
    }
}
fn file(dir: &Path, profile: bool) -> PathBuf {
    dir.join(if profile { "example.toml" } else { "config" })
}
#[test]
fn shared_and_profile_are_private_when_created() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("parent/profiles", true)] {
        let dir = root.join(name);
        let path = save(&dir, profile).unwrap();
        assert_eq!(mode(&dir) & 0o077, 0);
        assert_eq!(mode(&path) & 0o177, 0);
        assert!(fs::read_to_string(path).unwrap().contains("fake-key"));
    }
    assert_eq!(mode(&root.join("parent")) & 0o077, 0);
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn old_permissive_files_are_tightened_before_new_content() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let dir = root.join(name);
        fs::create_dir(&dir).unwrap();
        let path = file(&dir, profile);
        fs::write(&path, "old fake content").unwrap();
        fs::set_permissions(&path, fs::Permissions::from_mode(0o644)).unwrap();
        save(&dir, profile).unwrap();
        assert_eq!(mode(&path), 0o600);
        assert!(fs::read_to_string(&path).unwrap().contains("fake-key"));
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn restrictive_existing_modes_are_not_broadened() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let dir = root.join(name);
        fs::create_dir(&dir).unwrap();
        let path = file(&dir, profile);
        fs::write(&path, "old").unwrap();
        fs::set_permissions(&path, fs::Permissions::from_mode(0o200)).unwrap();
        save(&dir, profile).unwrap();
        assert_eq!(mode(&path), 0o200);
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn existing_directory_modes_are_not_changed() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let dir = root.join(name);
        fs::create_dir(&dir).unwrap();
        fs::set_permissions(&dir, fs::Permissions::from_mode(0o755)).unwrap();
        save(&dir, profile).unwrap();
        assert_eq!(mode(&dir), 0o755);
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn final_symlinks_are_rejected_without_touching_targets() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let dir = root.join(name);
        fs::create_dir(&dir).unwrap();
        let target = root.join(format!("{name}-sentinel"));
        fs::write(&target, "synthetic sentinel").unwrap();
        fs::set_permissions(&target, fs::Permissions::from_mode(0o644)).unwrap();
        symlink(&target, file(&dir, profile)).unwrap();
        assert!(save(&dir, profile).is_err());
        assert_eq!(fs::read_to_string(&target).unwrap(), "synthetic sentinel");
        assert_eq!(mode(&target), 0o644);
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn extra_hardlinks_are_rejected_without_touching_targets() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let dir = root.join(name);
        fs::create_dir(&dir).unwrap();
        let target = root.join(format!("{name}-sentinel"));
        fs::write(&target, "synthetic sentinel").unwrap();
        fs::hard_link(&target, file(&dir, profile)).unwrap();
        assert!(save(&dir, profile).is_err());
        assert_eq!(fs::read_to_string(&target).unwrap(), "synthetic sentinel");
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn final_config_directory_symlink_is_rejected() {
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let target = root.join(format!("{name}-target"));
        fs::create_dir(&target).unwrap();
        let alias = root.join(name);
        symlink(&target, &alias).unwrap();
        assert!(save(&alias, profile).is_err());
        assert!(!file(&target, profile).exists());
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn fifo_is_rejected_without_waiting_for_a_reader() {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;
    let root = fresh_dir();
    for (name, profile) in [("shared", false), ("profiles", true)] {
        let dir = root.join(name);
        fs::create_dir(&dir).unwrap();
        let fifo = CString::new(file(&dir, profile).as_os_str().as_bytes()).unwrap();
        assert_eq!(unsafe { libc::mkfifo(fifo.as_ptr(), 0o600) }, 0);
        assert!(save(&dir, profile).is_err());
    }
    fs::remove_dir_all(root).unwrap();
}
#[test]
fn profile_round_trips_fake_url_and_token() {
    let root = fresh_dir();
    save(&root, true).unwrap();
    assert_eq!(
        load_profile_from_dir(&root, "example").unwrap(),
        (
            "https://test.invalid".to_owned(),
            Some("fake-key".to_owned())
        )
    );
    fs::remove_dir_all(root).unwrap();
}
