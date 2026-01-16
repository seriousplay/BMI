module.exports = {
  apps: [
    {
      name: 'daodecision',
      script: 'serve',
      args: 'dist -l 3000',
      cwd: '/home/ubuntu/daodecision',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '1G',
      env: {
        NODE_ENV: 'production',
        PORT: 3000
      },
      error_file: '/home/ubuntu/daodecision/logs/error.log',
      out_file: '/home/ubuntu/daodecision/logs/out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true
    }
  ]
};
