const { app, BrowserWindow, session, shell, dialog } = require('electron');
const path = require('path');

// Single instance: second launch focuses the existing window.
const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  let mainWindow = null;

  function createWindow() {
    mainWindow = new BrowserWindow({
      width: 1280,
      height: 820,
      minWidth: 900,
      minHeight: 600,
      title: 'CourseCompass',
      icon: path.join(__dirname, 'icon.png'),
      backgroundColor: '#ffffff',
      autoHideMenuBar: true,
      webPreferences: {
        nodeIntegration: false,
        contextIsolation: true,
        sandbox: true
      }
    });

    mainWindow.loadFile(path.join(__dirname, 'index.html'));

    // Keep the app title fixed even if the page title changes.
    mainWindow.on('page-title-updated', (e) => {
      e.preventDefault();
      mainWindow.setTitle('CourseCompass');
    });

    // External links open in the system browser, not inside the app.
    mainWindow.webContents.setWindowOpenHandler(({ url }) => {
      if (/^https?:\/\//i.test(url)) shell.openExternal(url);
      return { action: 'deny' };
    });
    mainWindow.webContents.on('will-navigate', (e, url) => {
      if (!url.startsWith('file://')) {
        e.preventDefault();
        if (/^https?:\/\//i.test(url)) shell.openExternal(url);
      }
    });

    mainWindow.on('closed', () => { mainWindow = null; });
  }

  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(() => {
    // Downloads (PDF report, backup export): save-dialog with a sensible
    // default in the user's Downloads folder, keeping the app's filename.
    session.defaultSession.on('will-download', (event, item) => {
      const filename = item.getFilename() || 'coursecompass-download';
      const defaultPath = path.join(app.getPath('downloads'), filename);
      const savePath = dialog.showSaveDialogSync(mainWindow, {
        title: 'Save file',
        defaultPath
      });
      if (savePath) {
        item.setSavePath(savePath);
      } else {
        item.cancel();
      }
    });

    createWindow();

    app.on('activate', () => {
      if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
  });

  app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
  });
}
