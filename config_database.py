"""
config_database.py — configurações de banco/API

Defina aqui as credenciais do seu MySQL local (para desenvolvimento) ou os dados do API bridge
(quando o host remoto não aceita conexões diretas, por ex. InfinityFree).
"""

DB_CONFIG = {
    # Para conexão local (ex.: XAMPP/WAMP)
    "host": "localhost",
    "user": "root",
    "password": "Senai@118",
    "database": "somazoi_database",
}

# Se você usar um "API bridge" (recomendado quando o provedor não permite acesso remoto MySQL),
# ajuste estes valores para a URL do seu endpoint e uma chave secreta (opcional).
API_BRIDGE = {
    # URL base para sua API (ex.: https://seu-site.infinityfreeapp.com/api.php)
    "api_url": "",
    # Chave simples para autenticar requisições (mantenha secreta)
    "api_key": "",
}

# Se em produção o DB for remoto, ajuste DB_CONFIG com os dados apropriados.
