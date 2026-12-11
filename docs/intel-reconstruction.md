# Reconstruct on the future Intel workstation

The future i5-12600K/UHD 770 system is not the current NVIDIA machine and has not been validated. The distribution is not fixed; consult its current packages and seat setup. The Arch commands in [installation](install.md) are an example, not an Artix recipe. On Intel use the distribution's Intel/Mesa graphics stack, not NVIDIA-specific environment overrides. Do not remove or change the current NVIDIA driver to prepare this workstation.

## Preserve the final source and private data

The upstream remote is not a backup of this customization. Before reformatting, inspect `git status --short --branch`, commit desired changes in the final integration checkout, and separately back up anything uncommitted or ignored. `config.h` is tracked, but a bundle contains committed history only, not uncommitted edits or other home files. Review history and audits for personal information; keep the bundle private and encrypted. Separately back up fish configuration, wallpapers, password store and GPG keys securely; never commit secrets. Verify a backup is on a mounted drive outside the disk being reformatted.

```sh
# In the final integration checkout; replace the mounted path.
BACKUP=/path/to/mounted/backup
test -d "$BACKUP" || exit 1
git branch -f reconstruction-export HEAD
git bundle create "$BACKUP/dwl-custom.bundle" reconstruction-export
git bundle verify "$BACKUP/dwl-custom.bundle"
git rev-parse HEAD > "$BACKUP/dwl-custom.commit"
sha256sum "$BACKUP/dwl-custom.bundle" > "$BACKUP/dwl-custom.bundle.sha256"
```

This updates the local `reconstruction-export` branch; do not overwrite it if it contains work you need. Store a second independent backup, verify the recorded commit, and re-export after further commits. A checksum stored beside a bundle does not authenticate an untrusted backup.

## Restore and build

After installing the operating system and Git, verify the checksum using a trusted copy, then:

```sh
BACKUP=/path/to/mounted/backup
(cd "$BACKUP" && sha256sum -c dwl-custom.bundle.sha256)
mkdir -p "$HOME/src"
git clone -b reconstruction-export "$BACKUP/dwl-custom.bundle" "$HOME/src/dwl-custom"
cd "$HOME/src/dwl-custom"
git bundle verify "$BACKUP/dwl-custom.bundle"
git rev-parse HEAD
cat "$BACKUP/dwl-custom.commit"
```

Compare the IDs with the independently recorded final commit. Install dependencies and follow the conventional `config.h`, `make`, `make test`, `sudo make install` workflow in [installation](install.md). Set up a seat provider, owned private runtime directory and D-Bus according to the actual distribution. Restore personal config selectively; review fish login files before restoring and do not install automatic session startup by default. Configure optional pinentry and portals separately; package presence does not establish they work.

Manually start `startdwl` from a local login after saving work. Record actual results using the [native checklist](native-test-checklist.md). Intel GPU behavior, screen sharing and full desktop parity remain unverified. Keep private assets private: the bundled wallpaper's redistribution rights are unknown.
