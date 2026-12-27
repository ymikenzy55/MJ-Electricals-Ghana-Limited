const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const fs = require('fs');

let mainWindow;
let backendProcess;
let frontendPort = 3000;
let backendPort = 8000;

// Check if we're in development or production
const isDev = !app.isPackaged;

function findAvailablePort(startPort) {
  return new Promise((resolve) => {
    const net = require('net');
    const server = net.createServer();
    
    server.listen(startPort, () => {
      const { port } = server.address();
      server.close(() => resolve(port));
    });
    
    server.on('error', () => {
      resolve(findAvailablePort(startPort + 1));
    });
  });
}

async function startBackend() {
  return new Promise(async (resolve, reject) => {
    console.log('Starting backend server...');
    
    // Find available port for backend
    backendPort = await findAvailablePort(8000);
    console.log(`Backend will use port ${backendPort}`);
    
    let backendPath;
    let backendArgs;
    
    if (isDev) {
      // Development mode: use uv run
      backendPath = 'uv';
      backendArgs = [
        'run',
        'uvicorn',
        'app.main:app',
        '--host', '127.0.0.1',
        '--port', backendPort.toString()
      ];
      const backendDir = path.join(__dirname, '..', 'backend');
      
      backendProcess = spawn(backendPath, backendArgs, {
        cwd: backendDir,
        env: { ...process.env, PYTHONUNBUFFERED: '1' },
        shell: true
      });
    } else {
      // Production mode: use bundled executable
      backendPath = path.join(process.resourcesPath, 'backend', 'mj-pos-backend.exe');
      backendArgs = ['--port', backendPort.toString()];
      
      backendProcess = spawn(backendPath, backendArgs, {
        env: { ...process.env },
        shell: false
      });
    }
    
    backendProcess.stdout.on('data', (data) => {
      console.log(`Backend: ${data}`);
      if (data.includes('Uvicorn running') || data.includes('Application startup complete')) {
        resolve();
      }
    });
    
    backendProcess.stderr.on('data', (data) => {
      console.error(`Backend Error: ${data}`);
    });
    
    backendProcess.on('error', (error) => {
      console.error('Failed to start backend:', error);
      reject(error);
    });
    
    backendProcess.on('close', (code) => {
      console.log(`Backend process exited with code ${code}`);
    });
    
    // Timeout fallback
    setTimeout(() => resolve(), 5000);
  });
}

async function startFrontend() {
  return new Promise(async (resolve) => {
    console.log('Starting frontend server...');
    
    // Find available port for frontend
    frontendPort = await findAvailablePort(3000);
    console.log(`Frontend will use port ${frontendPort}`);
    
    if (isDev) {
      // Development mode: use Next.js dev server
      const frontendDir = path.join(__dirname, '..', 'frontend');
      const nextPath = path.join(frontendDir, 'node_modules', '.bin', 'next.cmd');
      
      const frontendProcess = spawn(nextPath, ['dev', '-p', frontendPort.toString()], {
        cwd: frontendDir,
        shell: true,
        env: {
          ...process.env,
          NEXT_PUBLIC_API_URL: `http://127.0.0.1:${backendPort}`
        }
      });
      
      frontendProcess.stdout.on('data', (data) => {
        console.log(`Frontend: ${data}`);
        if (data.includes('Ready in') || data.includes('compiled')) {
          setTimeout(() => resolve(), 2000);
        }
      });
      
      frontendProcess.stderr.on('data', (data) => {
        console.error(`Frontend Error: ${data}`);
      });
      
      // Timeout fallback
      setTimeout(() => resolve(), 10000);
    } else {
      // Production mode: serve static build
      const express = require('express');
      const frontendApp = express();
      const staticPath = path.join(process.resourcesPath, 'frontend-build');
      
      frontendApp.use(express.static(staticPath));
      frontendApp.get('*', (req, res) => {
        res.sendFile(path.join(staticPath, 'index.html'));
      });
      
      frontendApp.listen(frontendPort, () => {
        console.log(`Frontend server running on http://localhost:${frontendPort}`);
        resolve();
      });
    }
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 900,
    icon: path.join(__dirname, 'build', 'icon.png'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    autoHideMenuBar: true,
    title: 'MJ POS'
  });
  
  // Start with loading screen
  mainWindow.loadURL(`data:text/html;charset=utf-8,
    <!DOCTYPE html>
    <html>
      <head>
        <style>
          body {
            margin: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            background: linear-gradient(135deg, #061161 0%, #0A1C8C 100%);
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: white;
          }
          .container {
            text-align: center;
          }
          .logo {
            width: 100px;
            height: 100px;
            background: white;
            border-radius: 20px;
            margin: 0 auto 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 48px;
            font-weight: bold;
            color: #061161;
          }
          .spinner {
            border: 3px solid rgba(255, 255, 255, 0.3);
            border-top: 3px solid white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
          }
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
          h1 {
            font-size: 28px;
            margin: 0 0 10px;
          }
          p {
            font-size: 16px;
            opacity: 0.9;
            margin: 0;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="logo">MJ</div>
          <h1>MJ Electricals POS</h1>
          <div class="spinner"></div>
          <p>Starting application...</p>
        </div>
      </body>
    </html>
  `);
  
  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.on('ready', async () => {
  try {
    await startBackend();
    await startFrontend();
    
    createWindow();
    
    // Load the app
    setTimeout(() => {
      mainWindow.loadURL(`http://localhost:${frontendPort}`);
    }, 2000);
    
  } catch (error) {
    console.error('Failed to start application:', error);
    app.quit();
  }
});

app.on('window-all-closed', () => {
  if (backendProcess) {
    backendProcess.kill();
  }
  app.quit();
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});

app.on('before-quit', () => {
  if (backendProcess) {
    backendProcess.kill();
  }
});

// Expose electron API to renderer
ipcMain.handle('app-version', () => {
  return app.getVersion();
});

ipcMain.handle('is-desktop', () => {
  return true;
});
