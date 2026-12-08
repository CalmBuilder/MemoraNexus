//! Configuration resolution for the `fs` subcommand.
//!
//! Priority (highest first): explicit CLI flags > saved mount config
//! (`<dir>/.memoranexus-fs/config.json`) > the CLI's resolved API endpoint
//! (profile/env/default) > `fs`-specific defaults.
//!
//! The saved config is written when a folder is first mounted so that later
//! commands run against that folder (status/stop/sync) reuse the same bank and
//! endpoint without re-passing flags — and so the detached daemon can rehydrate
//! its target after re-exec.

use anyhow::{bail, Result};
use serde::{Deserialize, Serialize};
use std::env;
use std::fs;
use std::path::{Path, PathBuf};

use super::paths::CONTROL_DIR;

pub const DEFAULT_INTERVAL_SECONDS: u64 = 30;
pub const DEFAULT_DIR: &str = "./memoranexus-fs";

/// Effective configuration for a mount.
#[derive(Debug, Clone)]
pub struct MountConfig {
    /// Absolute path to the mount directory.
    pub dir: PathBuf,
    /// MemoraNexus API base URL (no trailing slash).
    pub api_url: String,
    /// Bearer token, if the API requires auth.
    pub api_token: Option<String>,
    /// Bank whose pages are mirrored.
    pub bank_id: String,
    /// Refresh interval in seconds for the sync loop.
    pub interval_seconds: u64,
    /// When false (the default), mirrored files are written read-only so agents
    /// cannot edit them. Set true to opt into editable files (still one-way).
    pub writable: bool,
}

/// Overrides supplied directly on the command line (all optional).
#[derive(Debug, Default, Clone)]
pub struct ConfigOverrides {
    pub dir: Option<String>,
    pub api_url: Option<String>,
    pub api_token: Option<String>,
    pub bank_id: Option<String>,
    pub interval_seconds: Option<u64>,
    /// Only `true` overrides — an unset flag leaves the saved/default value.
    pub writable: bool,
}

/// The CLI's already-resolved endpoint (from profile/env/default), used as the
/// baseline below explicit flags and the saved mount config.
#[derive(Debug, Clone)]
pub struct Baseline {
    pub api_url: String,
    pub api_key: Option<String>,
}

/// Partial config persisted alongside a mount.
#[derive(Debug, Default, Serialize, Deserialize)]
struct SavedConfig {
    #[serde(skip_serializing_if = "Option::is_none", default)]
    api_url: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none", default)]
    api_token: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none", default)]
    bank_id: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none", default)]
    interval_seconds: Option<u64>,
    #[serde(default)]
    writable: bool,
}

fn strip_trailing_slash(url: &str) -> String {
    url.trim_end_matches('/').to_string()
}

fn control_dir(dir: &Path) -> PathBuf {
    dir.join(CONTROL_DIR)
}

fn read_saved_config(dir: &Path) -> SavedConfig {
    let file = control_dir(dir).join("config.json");
    fs::read_to_string(file)
        .ok()
        .and_then(|raw| serde_json::from_str(&raw).ok())
        .unwrap_or_default()
}

/// Resolve the effective config for a command.
///
/// `require_bank` controls whether a missing bank id is a hard error (true for
/// commands that talk to the API; false for read-only local commands).
pub fn resolve_config(
    overrides: &ConfigOverrides,
    baseline: &Baseline,
    require_bank: bool,
) -> Result<MountConfig> {
    let dir_input = overrides
        .dir
        .clone()
        .or_else(|| env::var("MEMORANEXUS_FS_DIR").ok())
        .unwrap_or_else(|| DEFAULT_DIR.to_string());
    // Absolutize against the current dir without requiring the path to exist.
    let dir = {
        let p = PathBuf::from(&dir_input);
        if p.is_absolute() {
            p
        } else {
            env::current_dir().map(|cwd| cwd.join(&p)).unwrap_or(p)
        }
    };

    let saved = read_saved_config(&dir);

    let api_url = strip_trailing_slash(
        overrides
            .api_url
            .as_deref()
            .or(saved.api_url.as_deref())
            .unwrap_or(&baseline.api_url),
    );

    // A saved or baseline credential belongs to its own endpoint, not to any
    // different URL supplied through another source. Explicit --token remains
    // authoritative: the caller is deliberately choosing that credential.
    let saved_token = saved.api_url.as_deref().and_then(|saved_url| {
        (strip_trailing_slash(saved_url) == api_url)
            .then(|| saved.api_token.clone())
            .flatten()
    });
    let baseline_token = || {
        (strip_trailing_slash(&baseline.api_url) == api_url)
            .then(|| baseline.api_key.clone())
            .flatten()
    };
    let api_token = overrides
        .api_token
        .clone()
        .or(saved_token)
        .or_else(baseline_token);

    let bank_id = overrides
        .bank_id
        .clone()
        .or(saved.bank_id)
        .or_else(|| env::var("MEMORANEXUS_BANK_ID").ok())
        .unwrap_or_default();

    if require_bank && bank_id.is_empty() {
        bail!(
            "No bank specified. Pass --bank <id>, set MEMORANEXUS_BANK_ID, or run inside an already-mounted folder."
        );
    }

    let interval_seconds = overrides
        .interval_seconds
        .or(saved.interval_seconds)
        .or_else(|| {
            env::var("MEMORANEXUS_FS_INTERVAL")
                .ok()
                .and_then(|s| s.parse::<u64>().ok())
        })
        .filter(|&n| n >= 1)
        .unwrap_or(DEFAULT_INTERVAL_SECONDS);

    let writable = overrides.writable || saved.writable;

    Ok(MountConfig {
        dir,
        api_url,
        api_token,
        bank_id,
        interval_seconds,
        writable,
    })
}

/// Persist the parts of a config worth remembering for a mounted folder.
pub fn save_config(config: &MountConfig) -> Result<()> {
    let cdir = control_dir(&config.dir);
    prepare_control_dir(&config.dir, &cdir)?;
    let saved = SavedConfig {
        api_url: Some(config.api_url.clone()),
        api_token: config.api_token.clone(),
        bank_id: Some(config.bank_id.clone()),
        interval_seconds: Some(config.interval_seconds),
        writable: config.writable,
    };
    let mut body = serde_json::to_string_pretty(&saved)?;
    body.push('\n');
    write_private_config(&cdir.join("config.json"), &body)?;
    Ok(())
}

#[cfg(unix)]
fn prepare_control_dir(mount: &Path, control: &Path) -> Result<()> {
    use std::os::unix::fs::DirBuilderExt;

    // Preserve normal mount-directory creation, but create a new control
    // directory private from the outset. Do not chmod an existing directory.
    fs::create_dir_all(mount)?;
    let mut builder = fs::DirBuilder::new();
    builder.mode(0o700);
    match builder.create(control) {
        Ok(()) => {}
        Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => {}
        Err(err) => return Err(err.into()),
    }
    // A control directory supplied as a symlink must not redirect credentials.
    if !fs::symlink_metadata(control)?.file_type().is_dir() {
        bail!(
            "Mount control path is not a directory: {}",
            control.display()
        );
    }
    Ok(())
}

#[cfg(not(unix))]
fn prepare_control_dir(_mount: &Path, control: &Path) -> Result<()> {
    // Windows ACLs are inherited from the directory; Rust's portable file API
    // does not provide the same 0700/0600 guarantee as Unix modes.
    fs::create_dir_all(control)?;
    Ok(())
}

#[cfg(unix)]
fn write_private_config(path: &Path, body: &str) -> Result<()> {
    use std::io::Write;
    use std::os::unix::fs::{MetadataExt, OpenOptionsExt, PermissionsExt};

    // No truncate before checking the file and shrinking existing permissions.
    // O_NOFOLLOW rejects a credential-file symlink; nonblocking prevents a
    // malicious FIFO from stalling the caller before its file type is checked.
    let mut file = fs::OpenOptions::new()
        .write(true)
        .create(true)
        .mode(0o600)
        .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
        .open(path)?;
    let metadata = file.metadata()?;
    if !metadata.is_file() || metadata.nlink() != 1 {
        bail!(
            "Mount config is not a private regular file: {}",
            path.display()
        );
    }
    // Remove all group/other/execute bits without adding permissions removed by
    // the caller's umask. Work through the opened fd, never a symlink target.
    let mode = metadata.permissions().mode() & 0o600;
    file.set_permissions(fs::Permissions::from_mode(mode))?;
    file.set_len(0)?;
    file.write_all(body.as_bytes())?;
    Ok(())
}

#[cfg(not(unix))]
fn write_private_config(path: &Path, body: &str) -> Result<()> {
    // Uses inherited ACLs on Windows; it does not claim Unix-style isolation.
    fs::write(path, body)?;
    Ok(())
}

#[cfg(test)]
#[path = "config_url_tests.rs"]
mod config_url_tests;

#[cfg(test)]
#[path = "config_permissions_tests.rs"]
mod config_permissions_tests;
