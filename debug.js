console.log('=== Electron Debug ===');
console.log('Node version:', process.version);
console.log('Process type:', process.type);
console.log('__dirname:', __dirname);

try {
  const electron = require('electron');
  console.log('Electron type:', typeof electron);
  console.log('Electron keys:', Object.keys(electron || {}));

  if (electron) {
    console.log('electron.app:', typeof electron.app);
    console.log('electron.BrowserWindow:', typeof electron.BrowserWindow);
  }

  const { app, BrowserWindow } = electron;
  console.log('Destructured app:', typeof app);
  console.log('Destructured BrowserWindow:', typeof BrowserWindow);
} catch (error) {
  console.error('Error:', error.message);
  console.error('Stack:', error.stack);
}
