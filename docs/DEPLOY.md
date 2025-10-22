# 7XPay Gateway - Guia de Deploy

## Deploy Local

### Pré-requisitos
- Python 3.11+
- pip
- Git

### Sistema Administrativo

1. **Clone o repositório:**
```bash
git clone <repository-url>
cd 7xpay-gateway/admin-system
```

2. **Crie o ambiente virtual:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Execute a aplicação:**
```bash
python src/main.py
```

5. **Acesse o sistema:**
- URL: http://localhost:5000
- Email: contato.empresas.negocios@gmail.com
- Senha: 97556511

### Área do Cliente

1. **Navegue para o diretório:**
```bash
cd ../cliente-area
```

2. **Repita os passos 2-4 acima**

3. **Acesse o sistema:**
- URL: http://localhost:5000
- Contas de teste disponíveis no README

---

## Deploy em Produção

### Heroku

#### Sistema Administrativo

1. **Prepare o projeto:**
```bash
cd admin-system
echo "web: python src/main.py" > Procfile
```

2. **Crie a aplicação no Heroku:**
```bash
heroku create 7xpay-admin
```

3. **Configure variáveis de ambiente:**
```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key-here
```

4. **Deploy:**
```bash
git add .
git commit -m "Deploy admin system"
git push heroku master
```

#### Área do Cliente

```bash
cd ../cliente-area
echo "web: python src/main.py" > Procfile
heroku create 7xpay-cliente
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key-here
git add .
git commit -m "Deploy client area"
git push heroku master
```

### Vercel

1. **Instale a CLI do Vercel:**
```bash
npm i -g vercel
```

2. **Configure vercel.json:**
```json
{
  "version": 2,
  "builds": [
    {
      "src": "src/main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "src/main.py"
    }
  ]
}
```

3. **Deploy:**
```bash
vercel --prod
```

### Railway

1. **Conecte o repositório no Railway Dashboard**
2. **Configure variáveis de ambiente:**
   - `FLASK_ENV=production`
   - `SECRET_KEY=your-secret-key`
3. **Deploy automático será executado**

### DigitalOcean App Platform

1. **Crie um novo App no painel do DigitalOcean**
2. **Conecte o repositório GitHub**
3. **Configure o build command:**
   - Build: `pip install -r requirements.txt`
   - Run: `python src/main.py`
4. **Configure variáveis de ambiente**
5. **Deploy**

---

## Configurações de Produção

### Variáveis de Ambiente

Crie um arquivo `.env` para cada sistema:

```env
FLASK_ENV=production
SECRET_KEY=your-very-secure-secret-key-here
DATABASE_URL=sqlite:///database/app.db
```

### Segurança

1. **Altere a SECRET_KEY:**
```python
import secrets
print(secrets.token_hex(32))
```

2. **Configure HTTPS:**
- Use certificados SSL
- Redirecione HTTP para HTTPS

3. **Configure CORS se necessário:**
```python
from flask_cors import CORS
CORS(app, origins=['https://yourdomain.com'])
```

### Banco de Dados

#### SQLite (Desenvolvimento)
- Já configurado por padrão
- Arquivo local: `database/app.db`

#### PostgreSQL (Produção)
```python
# No main.py, substitua:
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///database/app.db')
```

#### MySQL (Produção)
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://user:password@host:port/database'
```

### Performance

1. **Use um servidor WSGI:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

2. **Configure cache:**
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})
```

3. **Use CDN para assets estáticos**

### Monitoramento

1. **Logs:**
```python
import logging
logging.basicConfig(level=logging.INFO)
```

2. **Health Check:**
```python
@app.route('/health')
def health_check():
    return {'status': 'healthy'}, 200
```

### Backup

1. **Banco de dados:**
```bash
# SQLite
cp database/app.db backup/app_$(date +%Y%m%d).db

# PostgreSQL
pg_dump $DATABASE_URL > backup/db_$(date +%Y%m%d).sql
```

2. **Arquivos:**
```bash
tar -czf backup/files_$(date +%Y%m%d).tar.gz src/ static/
```

---

## Domínio Personalizado

### Configuração DNS

1. **Adicione registros CNAME:**
```
admin.seudominio.com -> your-app.herokuapp.com
cliente.seudominio.com -> your-client-app.herokuapp.com
```

2. **Configure SSL:**
- Use Let's Encrypt (gratuito)
- Ou certificado pago

### Nginx (Opcional)

```nginx
server {
    listen 80;
    server_name admin.seudominio.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Troubleshooting

### Problemas Comuns

1. **Erro de módulo não encontrado:**
```bash
pip install -r requirements.txt
```

2. **Erro de banco de dados:**
```python
# Recrie as tabelas
with app.app_context():
    db.drop_all()
    db.create_all()
```

3. **Erro de porta em uso:**
```bash
# Mude a porta no main.py
app.run(host='0.0.0.0', port=8000, debug=False)
```

### Logs de Debug

```python
import logging
logging.basicConfig(level=logging.DEBUG)
app.logger.setLevel(logging.DEBUG)
```

