import fs from 'node:fs';
import path from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const templatesDir = path.join(root, 'templates');
const prototypesDir = path.join(root, 'prototypes');
const ideasDir = path.join(root, 'ideas');
const configPath = path.join(root, 'templates.json');

const args = process.argv.slice(2);

function readTemplates() {
  if (fs.existsSync(configPath)) {
    const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
    return config.templates.map((item) => ({
      id: item.id,
      name: item.name || item.id,
      description: item.description || '',
      path: item.path || item.id
    }));
  }

  return fs.readdirSync(templatesDir)
    .filter((name) => fs.statSync(path.join(templatesDir, name)).isDirectory())
    .map((name) => ({ id: name, name, description: '', path: name }));
}

function listTemplates() {
  console.log('Available templates:');
  for (const item of readTemplates()) {
    const desc = item.description ? ` - ${item.description}` : '';
    console.log(`- ${item.id}: ${item.name}${desc}`);
  }
}

function getSection(markdown, title) {
  const pattern = new RegExp(`^##\\s+${title}\\s*\\n([\\s\\S]*?)(?=^##\\s+|\\n#\\s+|$)`, 'm');
  const match = markdown.match(pattern);
  return match ? match[1].trim() : '';
}

function slugify(value) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9\u4e00-\u9fa5]+/g, '-')
    .replace(/^-+|-+$/g, '') || 'prototype';
}

function readIdea(ideaInput) {
  const ideaPath = path.isAbsolute(ideaInput)
    ? ideaInput
    : path.join(ideasDir, ideaInput);

  if (!fs.existsSync(ideaPath)) {
    console.error(`Idea not found: ${ideaInput}`);
    process.exit(1);
  }

  const markdown = fs.readFileSync(ideaPath, 'utf8');
  const titleMatch = markdown.match(/^#\s+(.+)$/m);
  const title = titleMatch ? titleMatch[1].trim() : path.basename(ideaPath, '.md');

  // 从想法卡片读取最少字段，用来直接生成 MVP 元信息。
  return {
    path: path.relative(root, ideaPath).replaceAll('\\', '/'),
    title,
    projectName: getSection(markdown, '项目名') || slugify(title),
    templateId: getSection(markdown, '选择模板'),
    hypothesis: getSection(markdown, '验证问题') || getSection(markdown, '核心假设'),
    hook: getSection(markdown, '核心钩子'),
    audience: getSection(markdown, '目标对象')
  };
}

function copyDir(from, to, projectName, projectId) {
  fs.mkdirSync(to, { recursive: true });

  for (const item of fs.readdirSync(from, { withFileTypes: true })) {
    const source = path.join(from, item.name);
    const target = path.join(to, item.name);

    if (item.isDirectory()) {
      copyDir(source, target, projectName, projectId);
      continue;
    }

    let content = fs.readFileSync(source);
    const textFile = /\.(json|html|css|js|ts|tsx|md|toml)$/i.test(item.name);

    if (textFile) {
      // 替换项目名和合法应用 ID，减少每个 MVP 的手动修改。
      content = Buffer.from(
        content
          .toString('utf8')
          .replaceAll('__PROJECT_NAME__', projectName)
          .replaceAll('__PROJECT_ID__', projectId)
      );
    }

    fs.writeFileSync(target, content);
  }
}

function renderSelector(templates, selectedIndex) {
  process.stdout.write('\x1Bc');
  console.log('请选择模板：使用 ↑/↓ 切换，Enter 确认，Ctrl+C 退出\n');

  templates.forEach((item, index) => {
    const pointer = index === selectedIndex ? '>' : ' ';
    const desc = item.description ? `  ${item.description}` : '';
    console.log(`${pointer} ${item.name} (${item.id})${desc}`);
  });
}

function selectTemplate(templates) {
  return new Promise((resolve) => {
    if (!process.stdin.isTTY) {
      console.error('当前终端不支持交互选择，请使用旧命令：mvplab run new <template> <project-name>');
      process.exit(1);
    }

    let selectedIndex = 0;
    readline.emitKeypressEvents(process.stdin);
    process.stdin.setRawMode(true);
    renderSelector(templates, selectedIndex);

    const onKeypress = (_, key) => {
      if (key.ctrl && key.name === 'c') {
        process.stdin.setRawMode(false);
        process.stdin.pause();
        process.exit(0);
      }

      if (key.name === 'up') selectedIndex = (selectedIndex - 1 + templates.length) % templates.length;
      if (key.name === 'down') selectedIndex = (selectedIndex + 1) % templates.length;

      if (key.name === 'return') {
        process.stdin.setRawMode(false);
        process.stdin.off('keypress', onKeypress);
        process.stdin.pause();
        process.stdout.write('\x1Bc');
        resolve(templates[selectedIndex]);
        return;
      }

      renderSelector(templates, selectedIndex);
    };

    process.stdin.on('keypress', onKeypress);
  });
}

function showUsage() {
  console.log('Usage:');
  console.log('  mvplab run new <project-name>');
  console.log('  mvplab run new <template> <project-name>');
  console.log('');
  console.log('Example:');
  console.log('  mvplab run new dodge-core');
  console.log('  mvplab run new game-2d-phaser dodge-core');
}

function ensureTemplateExists(template) {
  const templatePath = path.join(templatesDir, template.path);
  if (!fs.existsSync(templatePath)) {
    console.error(`Template path not found: ${template.path}`);
    process.exit(1);
  }
  return templatePath;
}

function createPrototype(template, projectName, meta = {}) {
  const templatePath = ensureTemplateExists(template);
  const targetPath = path.join(prototypesDir, projectName);
  const projectId = slugify(projectName).replace(/-/g, '_');

  if (fs.existsSync(targetPath)) {
    console.error(`Prototype already exists: ${projectName}`);
    return;
  }

  copyDir(templatePath, targetPath, projectName, projectId);

  fs.writeFileSync(
    path.join(targetPath, 'mvp.json'),
    `${JSON.stringify({
      name: projectName,
      template: template.id,
      idea: meta.idea || '',
      hypothesis: meta.hypothesis || '',
      hook: meta.hook || '',
      audience: meta.audience || '',
      status: 'draft'
    }, null, 2)}\n`
  );

  console.log(`Created prototypes/${projectName} from ${template.id}`);
}

async function main() {
  if (args.includes('--list')) {
    listTemplates();
    return;
  }

  const templates = readTemplates();
  const templateIds = new Set(templates.map((item) => item.id));

  if (args[0] === '--idea') {
    const ideaFile = args[1];
    if (!ideaFile) {
      console.log('Usage: mvplab run idea <idea-file>');
      return;
    }

    const idea = readIdea(ideaFile);
    const template = templates.find((item) => item.id === idea.templateId);
    if (!template) {
      console.error(`Idea template not found: ${idea.templateId || '(empty)'}`);
      return;
    }

    createPrototype(template, idea.projectName, {
      idea: idea.path,
      hypothesis: idea.hypothesis,
      hook: idea.hook,
      audience: idea.audience
    });
    return;
  }

  let template;
  let projectName;

  if (args.length >= 2 && templateIds.has(args[0])) {
    // 兼容旧命令：mvplab run new game-2d-phaser dodge-core
    template = templates.find((item) => item.id === args[0]);
    projectName = args[1];
  } else {
    projectName = args[0];
    if (!projectName) {
      showUsage();
      return;
    }
    template = await selectTemplate(templates);
  }

  createPrototype(template, projectName);
}

main();
