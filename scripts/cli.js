#!/usr/bin/env node

/**
 * AIWriteX CLI - 简洁命令行接口
 * 
 * 用法:
 *   aiwritex gen "主题"              生成文章
 *   aiwritex trend                   获取热点
 *   aiwritex html article.md         转换HTML
 *   aiwritex humanize article.md     去AI化
 *   aiwritex audit article.md        审计
 *   aiwritex config                  配置向导
 */

const { spawn } = require('child_process');
const path = require('path');

const SCRIPT_DIR = __dirname;
const BASE_DIR = path.resolve(SCRIPT_DIR, '..');

// 命令映射
const COMMANDS = {
  // 生成命令
  'gen': {
    alias: ['generate', 'g'],
    script: 'aiwritex.sh',
    args: ['generate']
  },
  // 热点命令  
  'trend': {
    alias: ['trends', 'hot', 't'],
    script: 'aiwritex.sh',
    args: ['trend']
  },
  // HTML转换
  'html': {
    alias: ['h'],
    script: 'aiwritex.sh',
    args: ['html']
  },
  // 去AI化
  'humanize': {
    alias: ['humanize', 'deai', 'hu'],
    script: 'aiwritex.sh',
    args: ['humanize']
  },
  // 审计
  'audit': {
    alias: ['a'],
    script: 'aiwritex.sh',
    args: ['audit']
  },
  // 配置
  'config': {
    alias: ['c'],
    script: 'aiwritex.sh',
    args: ['config']
  },
  // 心跳
  'heartbeat': {
    alias: ['hb'],
    script: 'heartbeat.sh',
    args: []
  },
  // 看板
  'dashboard': {
    alias: ['d', 'dash'],
    script: 'aiwritex.sh',
    args: ['dashboard']
  }
};

// 解析命令
function parseCommand(args) {
  const cmd = args[0];
  
  // 查找命令
  let command = COMMANDS[cmd];
  if (!command) {
    // 检查别名
    for (const [key, value] of Object.entries(COMMANDS)) {
      if (value.alias.includes(cmd)) {
        command = value;
        break;
      }
    }
  }
  
  if (!command) {
    return null;
  }
  
  return command;
}

// 执行脚本
function execute(command, args) {
  const scriptPath = path.join(SCRIPT_DIR, command.script);
  const scriptArgs = [...command.args, ...args];
  
  console.log(`> ${command.script} ${scriptArgs.join(' ')}`);
  
  const child = spawn('bash', [scriptPath, ...scriptArgs], {
    cwd: BASE_DIR,
    stdio: 'inherit'
  });
  
  child.on('exit', (code) => {
    process.exit(code);
  });
}

// 主函数
function main() {
  const args = process.argv.slice(2);
  
  if (args.length === 0) {
    console.log(`
AIWriteX CLI - 智能内容创作平台

用法:
  aiwritex <命令> [参数]

命令:
  gen, g          生成文章
  trend, t        获取热点
  html, h         HTML转换
  humanize, hu    去AI化
  audit, a        质量审计
  config, c       配置向导
  dashboard, d    管理看板

示例:
  aiwritex gen "AI发展趋势" -p wechat
  aiwritex trend --limit 10
  aiwritex html article.md -p wechat
`);
    process.exit(0);
  }
  
  const command = parseCommand(args);
  
  if (!command) {
    console.error(`错误: 未知命令 '${args[0]}'`);
    console.log(`运行 'aiwritex' 查看帮助`);
    process.exit(1);
  }
  
  // 提取命令参数
  const cmdArgs = args.slice(1);
  
  execute(command, cmdArgs);
}

main();
