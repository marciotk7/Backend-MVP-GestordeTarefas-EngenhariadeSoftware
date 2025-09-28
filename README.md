# Gerenciador de Tarefas - Backend

MVP desenvolvido para trabalho de pós-graduação em Desenvolvimento Full Stack Básico.

## Descrição

API REST para gerenciamento de tarefas pessoais com categorias, prazos e prioridades. Desenvolvida em Python com Flask, seguindo as key constraints propostas por Roy Fielding para arquiteturas web escaláveis.

## Funcionalidades

- **Gerenciamento de Tarefas**: Criar, listar, atualizar e excluir tarefas
- **Categorização**: Organizar tarefas por categorias personalizáveis
- **Prioridades**: Definir níveis de prioridade (Alta, Média, Baixa)
- **Status**: Controlar status das tarefas (Pendente, Concluída)
- **Prazos**: Definir datas de vencimento para tarefas
- **Filtros**: Buscar tarefas por status, prioridade e categoria
- **Documentação**: API documentada com Swagger/OpenAPI

## Tecnologias Utilizadas

- **Python 3.11+**
- **Flask 2.3.3** - Framework web
- **Flask-SQLAlchemy 3.0.5** - ORM para banco de dados
- **Flask-CORS 4.0.0** - Suporte a CORS
- **Flask-RESTX 1.2.0** - Extensão para APIs REST com documentação Swagger
- **SQLite** - Banco de dados
- **python-dateutil 2.8.2** - Manipulação de datas

## Instalação

### Pré-requisitos

- Python 3.11 ou superior
- pip (gerenciador de pacotes Python)

### Passos para instalação

1. **Clone ou baixe o projeto**
   ```bash
   cd backend
   ```

2. **Crie um ambiente virtual (recomendado)**
   ```bash
   python -m venv venv
   
   # No Windows
   venv\Scripts\activate
   
   # No Linux/Mac
   source venv/bin/activate
   ```

3. **Instale as dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute a aplicação**
   ```bash
   python app.py
   ```

5. **Acesse a aplicação**
   - Frontend: http://localhost:5000
   - Documentação da API: http://localhost:5000/docs/

## Estrutura do Projeto

```
backend/
├── app.py              # Arquivo principal da aplicação
├── config.py           # Configurações do Flask
├── models.py           # Modelos do banco de dados
├── routes.py           # Rotas da API
├── requirements.txt    # Dependências Python
├── README.md          # Este arquivo
├── static/            # Frontend (HTML, CSS, JS)
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── tasks.db          # Banco de dados SQLite (criado automaticamente)
```

## API Endpoints

### Tarefas

- `GET /tasks/` - Listar todas as tarefas
- `POST /tasks/` - Criar nova tarefa
- `GET /tasks/{id}` - Buscar tarefa específica
- `DELETE /tasks/{id}` - Excluir tarefa
- `PATCH /tasks/{id}/toggle-status` - Alternar status da tarefa

### Categorias

- `GET /categories/` - Listar todas as categorias
- `POST /categories/` - Criar nova categoria
- `GET /categories/{id}` - Buscar categoria específica
- `DELETE /categories/{id}` - Excluir categoria

### Parâmetros de Filtro (Tarefas)

- `status`: pendente, concluida
- `priority`: alta, media, baixa
- `category_id`: ID da categoria

## Exemplos de Uso

### Criar uma tarefa

```bash
curl -X POST http://localhost:5000/tasks/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Estudar Flask",
    "description": "Revisar conceitos de APIs REST",
    "priority": "alta",
    "due_date": "2024-12-31T23:59:59",
    "category_id": 1
  }'
```

### Listar tarefas pendentes

```bash
curl "http://localhost:5000/tasks/?status=pendente"
```

### Criar uma categoria

```bash
curl -X POST http://localhost:5000/categories/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Estudos",
    "description": "Tarefas relacionadas aos estudos",
    "color": "#007bff"
  }'
```

## Configuração

A aplicação pode ser configurada através de variáveis de ambiente:

- `FLASK_ENV`: Ambiente de execução (development, production)
- `SECRET_KEY`: Chave secreta para sessões
- `DATABASE_URL`: URL do banco de dados
- `PORT`: Porta do servidor (padrão: 5000)

## Banco de Dados

O banco de dados SQLite é criado automaticamente na primeira execução. As seguintes tabelas são criadas:

- **categories**: Armazena as categorias de tarefas
- **tasks**: Armazena as tarefas com relacionamento para categorias

Categorias padrão são criadas automaticamente:
- Trabalho
- Pessoal
- Estudo
- Saúde

## Desenvolvimento

Para desenvolvimento, execute com debug habilitado:

```bash
export FLASK_ENV=development
python app.py
```

## Documentação da API

A documentação completa da API está disponível em `/docs/` quando a aplicação estiver rodando, gerada automaticamente pelo Swagger/OpenAPI.

## Arquitetura

O projeto segue as key constraints de Roy Fielding:

1. **Separação de responsabilidades**: Cliente (frontend) e servidor (backend) separados
2. **Uniformidade de interfaces**: API REST padronizada
3. **Sistema em camadas**: Separação clara entre apresentação, lógica e dados
4. **Ausência de estados**: API stateless
5. **Código sob demanda**: Frontend dinâmico com JavaScript

## Licença

Este projeto foi desenvolvido para fins educacionais como parte do trabalho de pós-graduação.

