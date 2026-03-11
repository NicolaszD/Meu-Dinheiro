from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Categoria(models.Model):
    TIPO_CHOICES = [
        ('RECEITA', 'Receita'),
        ('DESPESA', 'Despesa'),
    ]
    
    nome = models.CharField(max_length=100, verbose_name='Nome')
    tipo = models.CharField(max_length=7, choices=TIPO_CHOICES, verbose_name='Tipo')
    cor = models.CharField(max_length=7, default='#4361ee', verbose_name='Cor')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Usuário')
    fixa = models.BooleanField(default=False, verbose_name='Categoria Fixa')  # CAMPO IMPORTANTE
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Categoria'
        verbose_name_plural = 'Categorias'
        ordering = ['tipo', 'nome']
        unique_together = ['nome', 'usuario']
    
    def __str__(self):
        return self.nome

class Transacao(models.Model):
    FORMA_PAGAMENTO = [
        ('DINHEIRO', 'Dinheiro'),
        ('CARTAO_CREDITO', 'Cartão de Crédito'),
        ('CARTAO_DEBITO', 'Cartão de Débito'),
        ('PIX', 'PIX'),
        ('TRANSFERENCIA', 'Transferência'),
        ('BOLETO', 'Boleto'),
    ]
    
    STATUS = [
        ('PAGO', 'Pago'),
        ('PENDENTE', 'Pendente'),
        ('CANCELADO', 'Cancelado'),
    ]
    
    descricao = models.CharField(max_length=200, verbose_name='Descrição')
    valor = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Valor')
    data = models.DateField(default=timezone.now, verbose_name='Data')
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, verbose_name='Categoria')
    forma_pagamento = models.CharField(max_length=20, choices=FORMA_PAGAMENTO, verbose_name='Forma de Pagamento')
    status = models.CharField(max_length=10, choices=STATUS, default='PENDENTE', verbose_name='Status')
    observacao = models.TextField(blank=True, null=True, verbose_name='Observação')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Usuário')
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Transação'
        verbose_name_plural = 'Transações'
        ordering = ['-data', '-data_criacao']
    
    def __str__(self):
        return f"{self.descricao} - R$ {self.valor}"