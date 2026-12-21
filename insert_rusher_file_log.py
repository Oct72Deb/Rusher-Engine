from pathlib import Path
import sys

target = Path("src/core/libraries/kernel/file_system.cpp")

if not target.is_file():
    print(f"ERREUR : fichier introuvable : {target}")
    sys.exit(1)

data = target.read_bytes()

# Preserve the file's existing newline convention.
newline = b"\r\n" if b"\r\n" in data else b"\n"

anchor = b"    bool exists = mnt->Exists(file->m_guest_name);"
if data.count(anchor) != 1:
    print("ERREUR : l'emplacement attendu n'a pas été trouvé exactement une fois.")
    print(f"Occurrences trouvées : {data.count(anchor)}")
    print("Aucune modification effectuée.")
    sys.exit(2)

addition = newline.join([
    b"",
    b"    // Rusher: log the PS4 guest path and its resolved host path.",
    b"    std::error_code cwd_error;",
    b"    const auto current_directory = fs::current_path(cwd_error);",
    b"    LOG_INFO(Kernel_Fs,",
    b'             "[FILE ACCESS] PS4 path=\'{}\' | normalized=\'{}\' | PC path=\'{}\' | exists={} | cwd=\'{}\'",',
    b"             raw_path, path,",
    b'             file->m_host_name.empty() ? "<UNRESOLVED>" : file->m_host_name.string(),',
    b"             exists,",
    b'             cwd_error ? "<UNAVAILABLE>" : current_directory.string());',
])

updated = data.replace(anchor, anchor + addition, 1)
backup = target.with_suffix(target.suffix + ".before_rusher_log.bak")

if backup.exists():
    print(f"Sauvegarde déjà présente : {backup}")
    print("Elle sera conservée.")
else:
    backup.write_bytes(data)

backup.write_bytes(data)
target.write_bytes(updated)

print("Modification effectuée.")
print(f"Sauvegarde : {backup}")
print(f"Fichier modifié : {target}")
print("Le log [FILE ACCESS] affichera le chemin PS4, le chemin Windows résolu,")
print("l'existence du fichier et le répertoire courant Windows.")
