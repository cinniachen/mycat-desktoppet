const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  platform: process.platform,
  quit: () => ipcRenderer.send('quit-pet'),
  move: (x, y) => ipcRenderer.send('move-pet', { x, y })
});
