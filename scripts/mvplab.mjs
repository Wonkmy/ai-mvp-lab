#!/usr/bin/env node

import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const labRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);

function runNode(script, scriptArgs) {
  const result = spawnSync(process.execPath, [script, ...scriptArgs], {
    cwd: labRoot,
    stdio: 'inherit'
  });
  process.exit(result.status ?? 0);
}

function runNpmScript(scriptName, scriptArgs) {
  const packagePath = path.join(process.cwd(), 'package.json');
  if (!fs.existsSync(packagePath)) {
    console.error('当前目录没有 package.json，请先进入具体 MVP 目录。');
    process.exit(1);
  }

  // 单个 MVP 内部仍然使用自己的 npm scripts，这里只做统一入口转发。
  const result = spawnSync('npm', ['run', scriptName, '--', ...scriptArgs], {
    cwd: process.cwd(),
    stdio: 'inherit',
    shell: true
  });
  process.exit(result.status ?? 0);
}

function showUsage() {
  console.log('Usage:');
  console.log('  mvplab run list');
  console.log('  mvplab run idea <idea-file>');
  console.log('  mvplab run new <template> <project-name>');
  console.log('  mvplab run new <project-name>');
  console.log('  mvplab run dev');
}

if (args[0] !== 'run') {
  showUsage();
  process.exit(0);
}

const command = args[1];
const commandArgs = args.slice(2);
const createPrototypeScript = path.join(labRoot, 'scripts', 'create-prototype.mjs');

if (command === 'list') {
  runNode(createPrototypeScript, ['--list']);
}

if (command === 'idea') {
  runNode(createPrototypeScript, ['--idea', ...commandArgs]);
}

if (command === 'new') {
  runNode(createPrototypeScript, commandArgs);
}

if (!command) {
  showUsage();
  process.exit(0);
}

runNpmScript(command, commandArgs);
