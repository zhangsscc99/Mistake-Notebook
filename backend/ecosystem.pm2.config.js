module.exports = {
  apps: [{
    name: 'mistake-notebook-backend',
    script: '/usr/bin/java',
    args: '-jar target/notebook-backend-1.0.0.jar --spring.profiles.active=prod',
    cwd: '/www/Mistake-Notebook/backend',
    interpreter: 'none',
    exec_mode: 'fork',
    out_file: '/www/Mistake-Notebook/backend/logs/out.log',
    error_file: '/www/Mistake-Notebook/backend/logs/err.log',
    autorestart: true,
    max_restarts: 10,
    min_uptime: '60s',
    restart_delay: 5000,
    env: { DB_USERNAME: 'root', DB_PASSWORD: 'wyt!!010611ABC', LANG: 'en_US.UTF-8' }
  }]
};
