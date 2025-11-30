#!/usr/bin/env node

import { spawn } from 'child_process';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Path to the Python server script
const serverPath = join(__dirname, '..', 'agriwiz_mcp_server.py');

// Check if Python 3 is available
const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';

// Spawn the Python process
const server = spawn(pythonCmd, [serverPath], {
  stdio: 'inherit',
  env: process.env
});

// Handle process termination
process.on('SIGINT', () => {
  server.kill('SIGINT');
});

process.on('SIGTERM', () => {
  server.kill('SIGTERM');
});

server.on('exit', (code) => {
  process.exit(code || 0);
});
