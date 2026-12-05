import { spawnSync } from 'node:child_process';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const rootDir = resolve(__dirname, '..');

function run(command, args, envOverrides = {}) {
  const isWinNpx = process.platform === 'win32' && command === 'npx';
  const result = spawnSync(isWinNpx ? 'npx.cmd' : command, args, {
    cwd: rootDir,
    stdio: 'inherit',
    shell: isWinNpx,
    env: {
      ...process.env,
      PYTHONPATH: resolve(rootDir, 'src'),
      ...envOverrides,
    },
  });
  if (result.status !== 0) {
    process.exit(result.status ?? 1);
  }
}

const task = process.argv[2];

switch (task) {
  case 'dev':
    run('uv', ['run', 'python', '-m', 'main'], { APP_ENV: process.env.APP_ENV ?? 'development' });
    break;
  case 'start':
    run('uv', ['run', 'python', '-m', 'main'], { APP_ENV: 'production', APP_DEBUG: 'false' });
    break;
  case 'build':
    run('uv', ['run', 'python', '-m', 'compileall', '-q', 'src']);
    run('uv', [
      'run',
      'python',
      '-c',
      'from common.swagger.openapi import build_openapi_spec; spec = build_openapi_spec(); assert spec["openapi"] == "3.1.0"; print("Build verified: OpenAPI", spec["openapi"])',
    ]);
    break;
  case 'type-check':
    run('uv', ['run', 'mypy', 'src']);
    break;
  case 'lint':
    run('uv', ['run', 'ruff', 'check', 'src']);
    run('uv', ['run', 'ruff', 'format', '--check', 'src']);
    break;
  case 'format':
    run('uv', ['run', 'ruff', 'format', 'src']);
    run('npx', ['prettier', '--write', '.']);
    break;
  case 'test':
    run('uv', ['run', 'pytest']);
    break;
  default:
    console.error(`Unknown task: ${task}`);
    process.exit(1);
}
