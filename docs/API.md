# 7XPay Gateway - Documentação da API

## Sistema Administrativo

### Autenticação Administrativa

#### POST /api/admin/login
Realiza login do administrador.

**Request:**
```json
{
    "email": "contato.empresas.negocios@gmail.com",
    "senha": "97556511"
}
```

**Response:**
```json
{
    "success": true,
    "message": "Login realizado com sucesso!",
    "admin": {
        "email": "contato.empresas.negocios@gmail.com"
    }
}
```

#### POST /api/admin/logout
Realiza logout do administrador.

#### GET /api/admin/check-session
Verifica se o administrador está logado.

### Dashboard

#### GET /api/dashboard/stats
Retorna estatísticas do dashboard administrativo.

**Response:**
```json
{
    "success": true,
    "stats": {
        "total_empresas": 3,
        "total_transacoes": 20,
        "valor_total_processado": 15750.50,
        "transacoes_pendentes": 5,
        "transacoes_aprovadas": 12,
        "transacoes_rejeitadas": 3
    }
}
```

### Empresas

#### GET /api/empresas
Lista todas as empresas cadastradas.

#### POST /api/empresas
Cria uma nova empresa.

**Request:**
```json
{
    "nome": "Empresa Exemplo",
    "cnpj": "12.345.678/0001-90",
    "email": "contato@empresa.com",
    "telefone": "(11) 99999-9999",
    "endereco": "Rua Exemplo, 123"
}
```

#### PUT /api/empresas/{id}
Atualiza dados de uma empresa.

#### DELETE /api/empresas/{id}
Remove uma empresa.

### Transações

#### GET /api/transacoes
Lista todas as transações.

#### PUT /api/transacoes/{id}
Atualiza status de uma transação.

**Request:**
```json
{
    "status": "aprovada"
}
```

---

## Área do Cliente

### Autenticação do Cliente

#### POST /api/cliente/login
Realiza login do cliente.

**Request:**
```json
{
    "email": "joao.silva@email.com",
    "senha": "123456"
}
```

**Response:**
```json
{
    "success": true,
    "message": "Login realizado com sucesso!",
    "cliente": {
        "id": 1,
        "nome": "João Silva",
        "email": "joao.silva@email.com",
        "saldo": 1500.50
    }
}
```

#### POST /api/cliente/register
Registra um novo cliente.

**Request:**
```json
{
    "nome": "Novo Cliente",
    "email": "cliente@email.com",
    "senha": "senha123",
    "cpf": "123.456.789-01",
    "telefone": "(11) 99999-9999"
}
```

#### POST /api/cliente/logout
Realiza logout do cliente.

#### GET /api/cliente/check-session
Verifica se o cliente está logado.

### Perfil do Cliente

#### GET /api/cliente/profile
Retorna dados do perfil do cliente.

#### PUT /api/cliente/profile
Atualiza dados do perfil do cliente.

### Dashboard do Cliente

#### GET /api/cliente/dashboard/stats
Retorna estatísticas do dashboard do cliente.

**Response:**
```json
{
    "success": true,
    "stats": {
        "saldo_atual": 1500.50,
        "total_transacoes": 10,
        "transacoes_pendentes": 2,
        "transacoes_aprovadas": 7,
        "valor_recebido": 2000.00,
        "valor_pago": 500.00,
        "transacoes_recentes": [...]
    }
}
```

### Transações do Cliente

#### GET /api/cliente/transacoes
Lista transações do cliente com paginação.

**Query Parameters:**
- `page` - Número da página (padrão: 1)
- `per_page` - Itens por página (padrão: 10)

#### GET /api/cliente/transacoes/{id}
Retorna detalhes de uma transação específica.

#### POST /api/cliente/pagamento
Cria uma nova transação de pagamento.

**Request:**
```json
{
    "valor": 100.00,
    "metodo_pagamento": "pix",
    "descricao": "Pagamento de produto"
}
```

#### GET /api/cliente/extrato
Retorna extrato completo com filtros.

**Query Parameters:**
- `data_inicio` - Data de início (YYYY-MM-DD)
- `data_fim` - Data de fim (YYYY-MM-DD)
- `tipo` - Tipo de transação (pagamento, recebimento, transferencia)
- `status` - Status da transação (pendente, aprovada, rejeitada)

---

## Códigos de Status HTTP

- `200` - Sucesso
- `201` - Criado com sucesso
- `400` - Dados inválidos
- `401` - Não autorizado
- `403` - Acesso negado
- `404` - Não encontrado
- `500` - Erro interno do servidor

## Autenticação

O sistema utiliza autenticação baseada em sessão. Após o login bem-sucedido, a sessão é mantida automaticamente pelo navegador através de cookies.

## Formatos de Data

Todas as datas são retornadas no formato ISO 8601:
```
2024-01-15T14:30:00
```

## Valores Monetários

Todos os valores monetários são representados como números decimais:
```json
{
    "valor": 1500.50
}
```

