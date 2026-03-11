# core/management/commands/criar_categorias_fixas.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Categoria

class Command(BaseCommand):
    help = 'Cria categorias fixas para todos os usuários'

    def handle(self, *args, **options):
        categorias_fixas = [
            # Receitas
            {'nome': 'Salário', 'tipo': 'RECEITA', 'cor': '#2ecc71'},
            {'nome': 'Freelance', 'tipo': 'RECEITA', 'cor': '#27ae60'},
            {'nome': 'Investimentos', 'tipo': 'RECEITA', 'cor': '#3498db'},
            {'nome': 'Outros Rendimentos', 'tipo': 'RECEITA', 'cor': '#9b59b6'},
            
            # Despesas
            {'nome': 'Comida', 'tipo': 'DESPESA', 'cor': '#e74c3c'},
            {'nome': 'Mercado', 'tipo': 'DESPESA', 'cor': '#c0392b'},
            {'nome': 'Assinaturas', 'tipo': 'DESPESA', 'cor': '#e67e22'},
            {'nome': 'Casa', 'tipo': 'DESPESA', 'cor': '#f39c12'},
            {'nome': 'Transporte', 'tipo': 'DESPESA', 'cor': '#16a085'},
            {'nome': 'Saúde', 'tipo': 'DESPESA', 'cor': '#1abc9c'},
            {'nome': 'Educação', 'tipo': 'DESPESA', 'cor': '#2980b9'},
            {'nome': 'Lazer', 'tipo': 'DESPESA', 'cor': '#8e44ad'},
            {'nome': 'Roupas', 'tipo': 'DESPESA', 'cor': '#d35400'},
            {'nome': 'Outros', 'tipo': 'DESPESA', 'cor': '#7f8c8d'},
        ]
        
        usuarios = User.objects.all()
        
        for usuario in usuarios:
            for cat in categorias_fixas:
                Categoria.objects.get_or_create(
                    nome=cat['nome'],
                    usuario=usuario,
                    defaults={
                        'tipo': cat['tipo'],
                        'cor': cat['cor'],
                        'fixa': True
                    }
                )
        
        self.stdout.write(self.style.SUCCESS('Categorias fixas criadas com sucesso!'))