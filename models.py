"""
Modelos de dados para o Gerenciador de Tarefas Pessoal.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from enum import Enum

db = SQLAlchemy()

class Priority(Enum):
    """Enum para níveis de prioridade das tarefas."""
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"

class TaskStatus(Enum):
    """Enum para status das tarefas."""
    PENDENTE = "pendente"
    CONCLUIDA = "concluida"

class Category(db.Model):
    """Modelo para categorias de tarefas."""
    
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.String(200))
    color = db.Column(db.String(7), default='#007bff')  # Cor em hexadecimal
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento com tarefas
    tasks = db.relationship('Task', backref='category', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Converte o objeto para dicionário."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'task_count': len(self.tasks)
        }
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Task(db.Model):
    """Modelo para tarefas."""
    
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.Enum(TaskStatus), default=TaskStatus.PENDENTE, nullable=False)
    priority = db.Column(db.Enum(Priority), default=Priority.MEDIA, nullable=False)
    due_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Chave estrangeira para categoria
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    
    def to_dict(self):
        """Converte o objeto para dicionário."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status.value if self.status else None,
            'priority': self.priority.value if self.priority else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'category_id': self.category_id,
            'category': self.category.to_dict() if self.category else None
        }
    
    def mark_as_completed(self):
        """Marca a tarefa como concluída."""
        self.status = TaskStatus.CONCLUIDA
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def mark_as_pending(self):
        """Marca a tarefa como pendente."""
        self.status = TaskStatus.PENDENTE
        self.completed_at = None
        self.updated_at = datetime.utcnow()
    
    @property
    def is_overdue(self):
        """Verifica se a tarefa está atrasada."""
        if self.due_date and self.status == TaskStatus.PENDENTE:
            return datetime.utcnow() > self.due_date
        return False
    
    def __repr__(self):
        return f'<Task {self.title}>'

