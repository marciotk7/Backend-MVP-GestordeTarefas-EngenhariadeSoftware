"""
Rotas da API para o Gerenciador de Tarefas Pessoal.
"""

from flask import request, jsonify
from flask_restx import Api, Resource, fields, Namespace
from datetime import datetime
from dateutil import parser
from models import db, Task, Category, Priority, TaskStatus

# Configuração da API
api = Api(
    version='1.0',
    title='Gerenciador de Tarefas Pessoal API',
    description='API para gerenciamento de tarefas pessoais com categorias, prazos e prioridades',
    doc='/docs/'
)

# Namespaces
tasks_ns = Namespace('tasks', description='Operações relacionadas a tarefas')
categories_ns = Namespace('categories', description='Operações relacionadas a categorias')

api.add_namespace(tasks_ns, path='/tasks')
api.add_namespace(categories_ns, path='/categories')

# Modelos para documentação Swagger
category_model = api.model('Category', {
    'id': fields.Integer(readonly=True, description='ID único da categoria'),
    'name': fields.String(required=True, description='Nome da categoria', max_length=50),
    'description': fields.String(description='Descrição da categoria', max_length=200),
    'color': fields.String(description='Cor da categoria em hexadecimal', default='#007bff'),
    'created_at': fields.DateTime(readonly=True, description='Data de criação'),
    'task_count': fields.Integer(readonly=True, description='Número de tarefas na categoria')
})

task_model = api.model('Task', {
    'id': fields.Integer(readonly=True, description='ID único da tarefa'),
    'title': fields.String(required=True, description='Título da tarefa', max_length=100),
    'description': fields.String(description='Descrição detalhada da tarefa'),
    'status': fields.String(description='Status da tarefa', enum=['pendente', 'concluida'], default='pendente'),
    'priority': fields.String(description='Prioridade da tarefa', enum=['baixa', 'media', 'alta'], default='media'),
    'due_date': fields.DateTime(description='Data de vencimento da tarefa'),
    'created_at': fields.DateTime(readonly=True, description='Data de criação'),
    'updated_at': fields.DateTime(readonly=True, description='Data da última atualização'),
    'completed_at': fields.DateTime(readonly=True, description='Data de conclusão'),
    'category_id': fields.Integer(description='ID da categoria da tarefa'),
    'category': fields.Nested(category_model, readonly=True, description='Dados da categoria')
})

# Input models (para criação/atualização)
category_input = api.model('CategoryInput', {
    'name': fields.String(required=True, description='Nome da categoria', max_length=50),
    'description': fields.String(description='Descrição da categoria', max_length=200),
    'color': fields.String(description='Cor da categoria em hexadecimal', default='#007bff')
})

task_input = api.model('TaskInput', {
    'title': fields.String(required=True, description='Título da tarefa', max_length=100),
    'description': fields.String(description='Descrição detalhada da tarefa'),
    'status': fields.String(description='Status da tarefa', enum=['pendente', 'concluida'], default='pendente'),
    'priority': fields.String(description='Prioridade da tarefa', enum=['baixa', 'media', 'alta'], default='media'),
    'due_date': fields.String(description='Data de vencimento da tarefa (ISO format)'),
    'category_id': fields.Integer(description='ID da categoria da tarefa')
})

# Rotas para Categorias
@categories_ns.route('/')
class CategoryList(Resource):
    @categories_ns.doc('list_categories')
    @categories_ns.marshal_list_with(category_model)
    def get(self):
        """Busca todas as categorias"""
        categories = Category.query.all()
        return [category.to_dict() for category in categories]
    
    @categories_ns.doc('create_category')
    @categories_ns.expect(category_input)
    @categories_ns.marshal_with(category_model, code=201)
    def post(self):
        """Cria uma nova categoria"""
        data = request.get_json()
        
        # Validação
        if not data or not data.get('name'):
            api.abort(400, 'Nome da categoria é obrigatório')
        
        # Verifica se já existe uma categoria com o mesmo nome
        existing_category = Category.query.filter_by(name=data['name']).first()
        if existing_category:
            api.abort(400, 'Já existe uma categoria com este nome')
        
        try:
            category = Category(
                name=data['name'],
                description=data.get('description', ''),
                color=data.get('color', '#007bff')
            )
            
            db.session.add(category)
            db.session.commit()
            
            return category.to_dict(), 201
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')

@categories_ns.route('/<int:id>')
@categories_ns.response(404, 'Categoria não encontrada')
@categories_ns.param('id', 'ID da categoria')
class CategoryResource(Resource):
    @categories_ns.doc('get_category')
    @categories_ns.marshal_with(category_model)
    def get(self, id):
        """Busca uma categoria específica"""
        category = Category.query.get_or_404(id)
        return category.to_dict()
    
    @categories_ns.doc('delete_category')
    def delete(self, id):
        """Exclui uma categoria"""
        category = Category.query.get_or_404(id)
        
        try:
            db.session.delete(category)
            db.session.commit()
            return {'message': 'Categoria excluída com sucesso'}, 200
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')

# Rotas para Tarefas
@tasks_ns.route('/')
class TaskList(Resource):
    @tasks_ns.doc('list_tasks')
    @tasks_ns.marshal_list_with(task_model)
    @tasks_ns.param('status', 'Filtrar por status (pendente, concluida)')
    @tasks_ns.param('priority', 'Filtrar por prioridade (baixa, media, alta)')
    @tasks_ns.param('category_id', 'Filtrar por categoria')
    def get(self):
        """Busca todas as tarefas com filtros opcionais"""
        query = Task.query
        
        # Aplicar filtros
        status = request.args.get('status')
        if status:
            try:
                status_enum = TaskStatus(status)
                query = query.filter(Task.status == status_enum)
            except ValueError:
                api.abort(400, f'Status inválido: {status}')
        
        priority = request.args.get('priority')
        if priority:
            try:
                priority_enum = Priority(priority)
                query = query.filter(Task.priority == priority_enum)
            except ValueError:
                api.abort(400, f'Prioridade inválida: {priority}')
        
        category_id = request.args.get('category_id')
        if category_id:
            try:
                category_id = int(category_id)
                query = query.filter(Task.category_id == category_id)
            except ValueError:
                api.abort(400, 'ID da categoria deve ser um número')
        
        tasks = query.order_by(Task.created_at.desc()).all()
        return [task.to_dict() for task in tasks]
    
    @tasks_ns.doc('create_task')
    @tasks_ns.expect(task_input)
    @tasks_ns.marshal_with(task_model, code=201)
    def post(self):
        """Cria uma nova tarefa"""
        data = request.get_json()
        
        # Validação
        if not data or not data.get('title'):
            api.abort(400, 'Título da tarefa é obrigatório')
        
        try:
            # Processar data de vencimento
            due_date = None
            if data.get('due_date'):
                try:
                    due_date = parser.isoparse(data['due_date'])
                except ValueError:
                    api.abort(400, 'Formato de data inválido. Use formato ISO (YYYY-MM-DDTHH:MM:SS)')
            
            # Validar categoria se fornecida
            category_id = data.get('category_id')
            if category_id is not None and category_id != '' and category_id != 0:
                category = Category.query.get(category_id)
                if not category:
                    api.abort(400, f'Categoria com ID {category_id} não encontrada')
            else:
                category_id = None
            
            # Validar status
            status = TaskStatus.PENDENTE
            if data.get('status'):
                try:
                    status = TaskStatus(data['status'])
                except ValueError:
                    api.abort(400, f'Status inválido: {data["status"]}')
            
            # Validar prioridade
            priority = Priority.MEDIA
            if data.get('priority'):
                try:
                    priority = Priority(data['priority'])
                except ValueError:
                    api.abort(400, f'Prioridade inválida: {data["priority"]}')
            
            task = Task(
                title=data['title'],
                description=data.get('description', ''),
                status=status,
                priority=priority,
                due_date=due_date,
                category_id=category_id
            )
            
            # Se a tarefa já está sendo criada como concluída, definir completed_at
            if status == TaskStatus.CONCLUIDA:
                task.completed_at = datetime.utcnow()
            
            db.session.add(task)
            db.session.commit()
            
            return task.to_dict(), 201
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')

@tasks_ns.route('/<int:id>')
@tasks_ns.response(404, 'Tarefa não encontrada')
@tasks_ns.param('id', 'ID da tarefa')
class TaskResource(Resource):
    @tasks_ns.doc('get_task')
    @tasks_ns.marshal_with(task_model)
    def get(self, id):
        """Busca uma tarefa específica"""
        task = Task.query.get_or_404(id)
        return task.to_dict()
    
    @tasks_ns.doc('update_task')
    @tasks_ns.expect(task_input)
    @tasks_ns.marshal_with(task_model)
    def put(self, id):
        """Atualiza uma tarefa"""
        task = Task.query.get_or_404(id)
        data = request.get_json()
        
        if not data:
            api.abort(400, 'Dados não fornecidos')
        
        try:
            # Atualizar campos básicos
            if 'title' in data:
                task.title = data['title']
            
            if 'description' in data:
                task.description = data['description']
            
            # Atualizar status
            if 'status' in data:
                try:
                    new_status = TaskStatus(data['status'])
                    old_status = task.status
                    task.status = new_status
                    
                    # Gerenciar completed_at baseado na mudança de status
                    if new_status == TaskStatus.CONCLUIDA and old_status != TaskStatus.CONCLUIDA:
                        task.completed_at = datetime.utcnow()
                    elif new_status == TaskStatus.PENDENTE and old_status == TaskStatus.CONCLUIDA:
                        task.completed_at = None
                        
                except ValueError:
                    api.abort(400, f'Status inválido: {data["status"]}')
            
            # Atualizar prioridade
            if 'priority' in data:
                try:
                    task.priority = Priority(data['priority'])
                except ValueError:
                    api.abort(400, f'Prioridade inválida: {data["priority"]}')
            
            # Atualizar data de vencimento
            if 'due_date' in data:
                if data['due_date']:
                    try:
                        task.due_date = parser.isoparse(data['due_date'])
                    except ValueError:
                        api.abort(400, 'Formato de data inválido. Use formato ISO (YYYY-MM-DDTHH:MM:SS)')
                else:
                    task.due_date = None
            
            # Atualizar categoria
            if 'category_id' in data:
                if data['category_id'] is not None and data['category_id'] != '' and data['category_id'] != 0:
                    category = Category.query.get(data['category_id'])
                    if not category:
                        api.abort(400, f'Categoria com ID {data["category_id"]} não encontrada')
                    task.category_id = data['category_id']
                else:
                    task.category_id = None
            
            task.updated_at = datetime.utcnow()
            db.session.commit()
            
            return task.to_dict()
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')
    
    @tasks_ns.doc('delete_task')
    def delete(self, id):
        """Exclui uma tarefa"""
        task = Task.query.get_or_404(id)
        
        try:
            db.session.delete(task)
            db.session.commit()
            return {'message': 'Tarefa excluída com sucesso'}, 200
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')


@tasks_ns.route('/<int:id>/toggle-status')
@tasks_ns.param('id', 'ID da tarefa')
class TaskToggleStatus(Resource):
    @tasks_ns.doc('toggle_task_status')
    @tasks_ns.marshal_with(task_model)
    def patch(self, id):
        """Alterna o status da tarefa entre pendente e concluída"""
        task = Task.query.get_or_404(id)
        
        try:
            if task.status == TaskStatus.PENDENTE:
                task.mark_as_completed()
            else:
                task.mark_as_pending()
            
            db.session.commit()
            return task.to_dict()
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')

# Rota PUT para categorias
@categories_ns.route('/<int:id>')
@categories_ns.response(404, 'Categoria não encontrada')
@categories_ns.param('id', 'ID da categoria')
class CategoryUpdateResource(Resource):
    @categories_ns.doc('update_category')
    @categories_ns.expect(category_input)
    @categories_ns.marshal_with(category_model)
    def put(self, id):
        """Atualiza uma categoria"""
        category = Category.query.get_or_404(id)
        data = request.get_json()
        
        if not data:
            api.abort(400, 'Dados não fornecidos')
        
        try:
            if 'name' in data:
                # Verifica se já existe outra categoria com o mesmo nome
                existing_category = Category.query.filter_by(name=data['name']).first()
                if existing_category and existing_category.id != id:
                    api.abort(400, 'Já existe uma categoria com este nome')
                category.name = data['name']
            
            if 'description' in data:
                category.description = data['description']
            
            if 'color' in data:
                category.color = data['color']
            
            db.session.commit()
            return category.to_dict()
        
        except Exception as e:
            db.session.rollback()
            api.abort(500, f'Erro interno do servidor: {str(e)}')

