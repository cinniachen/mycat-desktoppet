const { app, BrowserWindow, screen, ipcMain } = require('electron');
const path = require('path');

let petWindow = null;

function createPetWindow() {
  const { width: screenWidth, height: screenHeight } = screen.getPrimaryDisplay().workAreaSize;

  petWindow = new BrowserWindow({
    width: 200,
    height: 240,
    x: screenWidth - 220,
    y: screenHeight - 260,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    hasShadow: false,
    resizable: false,
    skipTaskbar: true,
    type: 'toolbar',
    movable: true,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    }
  });

  petWindow.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
  petWindow.setIgnoreMouseEvents(false);
  petWindow.loadFile('pet.html');
}

// IPC: 关闭窗口
ipcMain.on('quit-pet', () => {
  app.quit();
});

// IPC: 窗口移动到指定位置
ipcMain.on('move-pet', (event, { x, y }) => {
  if (petWindow) {
    const [wx, wy] = petWindow.getPosition();
    petWindow.setPosition(wx + x, wy + y);
  }
});

app.whenReady().then(() => {
  createPetWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createPetWindow();
  });
});

app.on('window-all-closed', () => {
  app.quit();
});
