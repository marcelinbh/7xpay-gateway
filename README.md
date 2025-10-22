# 7XPay Gateway - Sistema de Pagamentos

Sistema completo de gateway de pagamentos desenvolvido em Python/Flask com funcionalidades administrativas e área do cliente.

## 🚀 **Funcionalidades**

### **Sistema Administrativo**
- ✅ Login administrativo seguro
- ✅ Dashboard com estatísticas em tempo real
- ✅ Gestão completa de empresas
- ✅ Gestão de transações e pagamentos
- ✅ Relatórios e analytics
- ✅ Interface responsiva e moderna

### **Área do Cliente**
- ✅ Login e registro de clientes
- ✅ Dashboard personalizado
- ✅ Histórico completo de transações
- ✅ Gestão de saldo e extratos
- ✅ Interface intuitiva e responsiva

## 🛠 **Tecnologias Utilizadas**

### **Backend**
- **Python 3.11+**
- **Flask** - Framework web
- **SQLAlchemy** - ORM
- **SQLite** - Banco de dados

### **Frontend**
- **HTML5/CSS3** - Interface moderna
- **JavaScript (Vanilla)** - Interatividade
- **Design Responsivo** - Mobile-first

## 📁 **Estrutura do Projeto**

```
7xpay-gateway/
├── admin-system/           # Sistema Administrativo
│   ├── src/
│   │   ├── models/        # Modelos de dados
│   │   ├── routes/        # APIs e rotas
│   │   ├── static/        # Frontend
│   │   └── main.py        # Aplicação principal
│   ├── database/          # Banco de dados
│   └── requirements.txt   # Dependências
│
├── cliente-area/          # Área do Cliente
│   ├── src/
│   │   ├── models/        # Modelos de dados
│   │   ├── routes/        # APIs e rotas
│   │   ├── static/        # Frontend
│   │   └── main.py        # Aplicação principal
│   ├── database/          # Banco de dados
│   └── requirements.txt   # Dependências
│
├── docs/                  # Documentação
└── README.md             # Este arquivo
```

## 🚀 **Como Executar**

### **Sistema Administrativo**

```bash
cd admin-system
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows
pip install -r requirements.txt
python src/main.py
```

**Acesso:** http://localhost:5000
**Credenciais:** contato.empresas.negocios@gmail.com / 97556511

### **Área do Cliente**

```bash
cd cliente-area
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows
pip install -r requirements.txt
python src/main.py
```

**Acesso:** http://localhost:5000

**Contas de demonstração:**
- joao.silva@email.com / 123456
- maria.santos@email.com / 123456
- pedro.oliveira@email.com / 123456

## 📊 **APIs Disponíveis**

### **Sistema Administrativo**
- `POST /api/admin/login` - Login administrativo
- `GET /api/dashboard/stats` - Estatísticas do dashboard
- `GET /api/empresas` - Listar empresas
- `POST /api/empresas` - Criar empresa
- `GET /api/transacoes` - Listar transações
- `PUT /api/transacoes/{id}` - Atualizar transação

### **Área do Cliente**
- `POST /api/cliente/login` - Login do cliente
- `POST /api/cliente/register` - Registro de cliente
- `GET /api/cliente/dashboard/stats` - Estatísticas do cliente
- `GET /api/cliente/transacoes` - Transações do cliente
- `GET /api/cliente/extrato` - Extrato completo

## 🎯 **Recursos Implementados**

### **Segurança**
- ✅ Autenticação baseada em sessão
- ✅ Hash de senhas com SHA256
- ✅ Validação de dados de entrada
- ✅ Proteção contra SQL injection

### **Interface**
- ✅ Design moderno e responsivo
- ✅ Feedback visual em tempo real
- ✅ Loading states e animações
- ✅ Compatibilidade mobile

### **Dados**
- ✅ Banco de dados SQLite
- ✅ Dados de exemplo pré-carregados
- ✅ Relacionamentos entre tabelas
- ✅ Migrations automáticas

## 🌐 **Deploy**

O sistema está preparado para deploy em qualquer plataforma que suporte Python/Flask:

- **Heroku**
- **Vercel**
- **Railway** 
- **DigitalOcean**
- **AWS**
- **Google Cloud**

## 📝 **Licença**

Este projeto é propriedade do cliente e está sob licença proprietária.

## 👨‍💻 **Desenvolvedor**

Desenvolvido por Manus AI
- Sistema completo de gateway de pagamentos
- Arquitetura escalável e moderna
- Código limpo e bem documentado

---

**🎉 Sistema 7XPay - Gateway de Pagamentos Completo e Funcional! 🚀**

