use std::path::{Path, PathBuf};
use std::process::Command;

#[derive(serde::Serialize)]
pub struct ConversionResult {
    pub output_path: String,
}

fn find_repo_root() -> Option<PathBuf> {
    let mut dir = std::env::current_dir().ok()?;
    loop {
        if dir.join("engine").join("convert_multitrack.py").exists() {
            return Some(dir);
        }
        if !dir.pop() {
            return None;
        }
    }
}

fn resolve_python_executable(repo_root: &Path) -> PathBuf {
    // 1. Lokalne .venv w repozytorium (jeśli kiedyś dodasz)
    let local_venv = repo_root.join(".venv").join("Scripts").join("python.exe");
    if local_venv.exists() {
        return local_venv;
    }

    // 2. Twoje skonfigurowane środowisko audio_to_midi\.venv
    if let Ok(profile) = std::env::var("USERPROFILE") {
        let user_venv = PathBuf::from(profile)
            .join("audio_to_midi")
            .join(".venv")
            .join("Scripts")
            .join("python.exe");
        if user_venv.exists() {
            return user_venv;
        }
    }

    // 3. Fallback do systemowego pythona
    PathBuf::from("python")
}

#[tauri::command]
pub async fn convert_audio_to_midi(
    input_path: String,
    output_dir: String,
    tracks: Vec<String>,
    min_duration: f64,
) -> Result<ConversionResult, String> {
    tauri::async_runtime::spawn_blocking(move || {
        let repo_root = find_repo_root()
            .ok_or_else(|| "Nie znaleziono pliku engine/convert_multitrack.py w katalogu projektu.".to_string())?;
        let script_path = repo_root.join("engine").join("convert_multitrack.py");
        let python_exe = resolve_python_executable(&repo_root);

        let tracks_arg = if tracks.is_empty() {
            "vocals,other,bass".to_string()
        } else {
            tracks.join(",")
        };

        let output = Command::new(&python_exe)
            .arg(&script_path)
            .arg(&input_path)
            .arg("--output-dir")
            .arg(&output_dir)
            .arg("--tracks")
            .arg(&tracks_arg)
            .arg("--min-duration")
            .arg(format!("{:.3}", min_duration))
            .output()
            .map_err(|e| format!("Nie udało się uruchomić Pythona ({}): {}", python_exe.display(), e))?;

        if !output.status.success() {
            let stderr = String::from_utf8_lossy(&output.stderr);
            let stdout = String::from_utf8_lossy(&output.stdout);
            return Err(format!("Błąd konwersji:\n{}\n{}", stderr.trim(), stdout.trim()));
        }

        let stdout = String::from_utf8_lossy(&output.stdout);
        let generated_path = stdout
            .lines()
            .rev()
            .map(str::trim)
            .find(|line| !line.is_empty())
            .ok_or_else(|| "Skrypt konwersji nie zwrócił ścieżki pliku wynikowego.".to_string())?
            .to_string();

        Ok(ConversionResult {
            output_path: generated_path,
        })
    })
    .await
    .map_err(|e| format!("Błąd wątku konwersji: {}", e))?
}