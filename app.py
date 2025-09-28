"""
Aplicação principal do Gerenciador de Tarefas Pessoal.
MVP para trabalho de pós-graduação.
"""

import os
from flask import Flask, send_from_directory, send_file
from flask_cors import CORS
from config import config
from models import db, Category, Task, Priority, TaskStatus
from routes import api

def create_app(config_name=None):
    """Factory function para criar a aplicação Flask."""
    
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Inicializar extensões
    db.init_app(app)
    
    # Configurar CORS
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Rotas para servir o frontend (antes da API)
    @app.route('/')
    def serve_frontend():
        """Serve a página principal do frontend."""
        return send_from_directory('static', 'index.html')
    
    @app.route('/<path:path>')
    def serve_static_files(path):
        """Serve arquivos estáticos do frontend."""
        # Verificar se é uma rota da API
        if path.startswith('tasks') or path.startswith('categories') or path.startswith('docs') or path.startswith('swagger'):
            # Deixar a API lidar com essas rotas
            from werkzeug.exceptions import NotFound
            raise NotFound()
        
        try:
            return send_from_directory('static', path)
        except FileNotFoundError:
            # Se o arquivo não for encontrado, serve a página principal (SPA routing)
            return send_from_directory('static', 'index.html')
    
    # Inicializar API depois das rotas estáticas
    api.init_app(app)
    
    # Criar tabelas do banco de dados
    with app.app_context():
        db.create_all()
        
        # Criar categorias padrão se não existirem
        create_default_categories()
    
    return app

def create_default_categories():
    """Cria categorias padrão se não existirem."""
    
    default_categories = [
        {
            'name': 'Trabalho',
            'description': 'Tarefas relacionadas ao trabalho e carreira',
            'color': '#007bff'
        },
        {
            'name': 'Pessoal',
            'description': 'Tarefas pessoais e da vida cotidiana',
            'color': '#28a745'
        },
        {
            'name': 'Estudo',
            'description': 'Tarefas relacionadas a estudos e aprendizado',
            'color': '#ffc107'
        },
        {
            'name': 'Saúde',
            'description': 'Tarefas relacionadas à saúde e bem-estar',
            'color': '#dc3545'
        }
    ]
    
    for cat_data in default_categories:
        existing_category = Category.query.filter_by(name=cat_data['name']).first()
        if not existing_category:
            category = Category(
                name=cat_data['name'],
                description=cat_data['description'],
                color=cat_data['color']
            )
            db.session.add(category)
    
    try:
        db.session.commit()
        print("Categorias padrão criadas com sucesso!")
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar categorias padrão: {e}")

if __name__ == '__main__':
    app = create_app()
    
    # Configurações para desenvolvimento
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print(f"Iniciando servidor na porta {port}")
    print(f"Documentação da API disponível em: http://localhost:{port}/docs/")
    
    app.run(host='0.0.0.0', port=port, debug=debug)

