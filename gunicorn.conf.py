# gunicorn.conf.py

import multiprocessing

# Adresse d'écoute
bind    = "127.0.0.1:8000"

# Nombre de workers : (2 × CPU) + 1
workers = multiprocessing.cpu_count() * 2 + 1

# Type de worker
worker_class = "sync"

# Timeouts
timeout       = 30
keepalive     = 5
graceful_timeout = 30

# Logs
accesslog = "/var/log/gunicorn/access.log"
errorlog  = "/var/log/gunicorn/error.log"
loglevel  = "warning"

# Sécurité
limit_request_line   = 4096
limit_request_fields = 100

# Rechargement auto (désactiver en prod)
reload = False