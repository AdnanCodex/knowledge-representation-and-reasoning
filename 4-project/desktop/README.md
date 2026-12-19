# CourseCompass Desktop (Windows)

Electron wrapper around the same `web/index.html`. Data persists in
`%APPDATA%\CourseCompass` (IndexedDB); PDF/backup downloads get a Save
dialog; backup import uses the native file picker. Works offline.

Download the ready installer from the repository Releases page
(`CourseCompass-Setup.exe`, single file, per-user install, no admin).
First run may show SmartScreen: **More info → Run anyway** (unsigned).

Rebuild: package the Electron app folder as `CourseCompass-win32-x64/`
(next to `installer.nsi`, with `icon.ico`), then run `makensis installer.nsi`.
