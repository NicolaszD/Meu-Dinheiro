from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta, date
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Transacao, Categoria
from .forms import TransacaoForm, CategoriaForm, RelatorioForm

# ==================== DASHBOARD ====================
@login_required
def dashboard(request):
    hoje = timezone.now().date()

    # --- Limites do mês atual (para os cards do mês) ---
    primeiro_dia_mes = hoje.replace(day=1)
    if hoje.month == 12:
        ultimo_dia_mes = date(hoje.year, 12, 31)
    else:
        ultimo_dia_mes = (primeiro_dia_mes + timedelta(days=32)).replace(day=1) - timedelta(days=1)

    receitas_mes = Transacao.objects.filter(
        usuario=request.user,
        data__range=[primeiro_dia_mes, ultimo_dia_mes],
        categoria__tipo='RECEITA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0

    despesas_mes = Transacao.objects.filter(
        usuario=request.user,
        data__range=[primeiro_dia_mes, ultimo_dia_mes],
        categoria__tipo='DESPESA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0

    saldo_mes = float(receitas_mes) - float(despesas_mes)

    # --- Patrimônio total histórico ---
    todas_receitas = Transacao.objects.filter(
        usuario=request.user,
        categoria__tipo='RECEITA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0

    todas_despesas = Transacao.objects.filter(
        usuario=request.user,
        categoria__tipo='DESPESA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0

    patrimonio_total = float(todas_receitas) - float(todas_despesas)

    # ===== Evolução do patrimônio (últimos 6 meses de calendário) =====
    def first_day_of_month(d): return d.replace(day=1)
    def add_months(d, months):
        y = d.year + (d.month - 1 + months) // 12
        m = (d.month - 1 + months) % 12 + 1
        return date(y, m, 1)
    def last_day_of_month(d1):
        if d1.month == 12:
            return date(d1.year, 12, 31)
        return add_months(d1, 1) - timedelta(days=1)

    mes_atual_inicio = first_day_of_month(hoje)
    meses = [add_months(mes_atual_inicio, i) for i in range(-5, 0 + 1)]  # -5..0
    meses.sort()

    # Saldo ANTES do período (último dia do mês anterior ao 1º mês exibido)
    primeiro_mes_inicio = meses[0]
    mes_anterior_fim = primeiro_mes_inicio - timedelta(days=1)
    receitas_ate_anterior = Transacao.objects.filter(
        usuario=request.user,
        data__lte=mes_anterior_fim,
        categoria__tipo='RECEITA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0
    despesas_ate_anterior = Transacao.objects.filter(
        usuario=request.user,
        data__lte=mes_anterior_fim,
        categoria__tipo='DESPESA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0
    patrimonio_inicial = float(receitas_ate_anterior) - float(despesas_ate_anterior)

    # Série acumulada (fim de cada mês; no mês atual, até hoje)
    patrimonio_meses = []
    for i, inicio_mes in enumerate(meses):
        fim_mes = last_day_of_month(inicio_mes)
        if i == len(meses) - 1:
            fim_mes = hoje
        receitas_ate = Transacao.objects.filter(
            usuario=request.user,
            data__lte=fim_mes,
            categoria__tipo='RECEITA',
            status='PAGO'
        ).aggregate(total=Sum('valor'))['total'] or 0
        despesas_ate = Transacao.objects.filter(
            usuario=request.user,
            data__lte=fim_mes,
            categoria__tipo='DESPESA',
            status='PAGO'
        ).aggregate(total=Sum('valor'))['total'] or 0
        patrimonio_ate = float(receitas_ate) - float(despesas_ate)
        patrimonio_meses.append({
            'mes': inicio_mes.strftime('%b/%Y'),
            'valor': patrimonio_ate
        })

    patrimonio_atual = patrimonio_meses[-1]['valor'] if patrimonio_meses else patrimonio_total
    variacao = patrimonio_atual - patrimonio_inicial

    # (Opcional) Debug
    print("=" * 50)
    print("DEBUG - EVOLUÇÃO DO PATRIMÔNIO:")
    print(f"Patrimônio INICIAL (antes do período): R$ {patrimonio_inicial:.2f}")
    for item in patrimonio_meses:
        print(f"{item['mes']}: R$ {item['valor']:.2f}")
    print(f"Patrimônio TOTAL (card): R$ {patrimonio_total:.2f}")
    print("=" * 50)

    # Despesas por categoria do mês
    despesas_categoria_qs = Transacao.objects.filter(
        usuario=request.user,
        data__range=[primeiro_dia_mes, ultimo_dia_mes],
        categoria__tipo='DESPESA',
        status='PAGO'
    ).values('categoria__nome', 'categoria__cor').annotate(
        total=Sum('valor')
    ).order_by('-total')
    
    despesas_categoria = [
        {'categoria__nome': x['categoria__nome'], 'categoria__cor': x['categoria__cor'], 'total': float(x['total'])}
        for x in despesas_categoria_qs
    ]
    
    top_despesas_qs = despesas_categoria_qs[:5]
    top_despesas = [
        {'categoria__nome': x['categoria__nome'], 'categoria__cor': x['categoria__cor'], 'total': float(x['total'])}
        for x in top_despesas_qs
    ]

    # Transações recentes (assumindo que existe esta variável)
    transacoes_recentes = Transacao.objects.filter(
        usuario=request.user
    ).order_by('-data')[:10]
    
    total_transacoes = Transacao.objects.filter(
        usuario=request.user
    ).count()

    # Labels de borda do período para o template (evita usar .last em lista)
    mes_inicial_label = meses[0].strftime('%b/%Y') if meses else ''
    mes_final_label = meses[-1].strftime('%b/%Y') if meses else ''

    context = {
        'receitas_mes': float(receitas_mes),
        'despesas_mes': float(despesas_mes),
        'saldo_mes': saldo_mes,
        'patrimonio_total': patrimonio_total,
        'patrimonio_meses': patrimonio_meses,
        'transacoes_recentes': transacoes_recentes,
        'despesas_categoria': despesas_categoria,
        'top_despesas': top_despesas,
        'total_transacoes': total_transacoes,
        'patrimonio_inicial': patrimonio_inicial,
        'patrimonio_atual': patrimonio_atual,
        'variacao': variacao,
        'mes_inicial_label': mes_inicial_label,
        'mes_final_label': mes_final_label,
    }
    
    return render(request, 'core/dashboard.html', context)
# ==================== TRANSAÇÕES ====================
@login_required
def transacao_list(request):
    transacoes = Transacao.objects.filter(
        usuario=request.user
    ).select_related('categoria').order_by('-data', '-data_criacao')
    
    # Filtros
    tipo = request.GET.get('tipo')
    categoria_id = request.GET.get('categoria')
    status = request.GET.get('status')
    
    if tipo:
        transacoes = transacoes.filter(categoria__tipo=tipo)
    if categoria_id:
        transacoes = transacoes.filter(categoria_id=categoria_id)
    if status:
        transacoes = transacoes.filter(status=status)
    
    categorias = Categoria.objects.filter(usuario=request.user)
    
    # Totais
    total_receitas = transacoes.filter(categoria__tipo='RECEITA', status='PAGO').aggregate(Sum('valor'))['valor__sum'] or 0
    total_despesas = transacoes.filter(categoria__tipo='DESPESA', status='PAGO').aggregate(Sum('valor'))['valor__sum'] or 0
    
    context = {
        'transacoes': transacoes,
        'categorias': categorias,
        'filtro_tipo': tipo,
        'filtro_categoria': categoria_id,
        'filtro_status': status,
        'total_receitas': float(total_receitas),
        'total_despesas': float(total_despesas),
        'saldo': float(total_receitas) - float(total_despesas),
    }
    return render(request, 'core/transacao_list.html', context)


@login_required
def transacao_create(request):
    if request.method == 'POST':
        form = TransacaoForm(request.user, request.POST)
        if form.is_valid():
            transacao = form.save(commit=False)
            transacao.usuario = request.user
            transacao.save()
            messages.success(request, '💰 Transação cadastrada com sucesso!')
            return redirect('transacao_list')
    else:
        form = TransacaoForm(request.user)
    
    return render(request, 'core/transacao_form.html', {'form': form, 'titulo': 'Nova Transação'})


@login_required
def transacao_update(request, pk):
    transacao = get_object_or_404(Transacao, pk=pk, usuario=request.user)
    if request.method == 'POST':
        form = TransacaoForm(request.user, request.POST, instance=transacao)
        if form.is_valid():
            form.save()
            messages.success(request, '✏️ Transação atualizada com sucesso!')
            return redirect('transacao_list')
    else:
        form = TransacaoForm(request.user, instance=transacao)
    
    return render(request, 'core/transacao_form.html', {'form': form, 'titulo': 'Editar Transação'})


@login_required
def transacao_delete(request, pk):
    transacao = get_object_or_404(Transacao, pk=pk, usuario=request.user)
    if request.method == 'POST':
        transacao.delete()
        messages.success(request, '🗑️ Transação excluída com sucesso!')
        return redirect('transacao_list')
    
    return render(request, 'core/confirm_delete.html', {'obj': transacao, 'tipo': 'transação'})


# ==================== CATEGORIAS ====================
# ==================== CATEGORIAS ====================
@login_required
def categoria_list(request):
    categorias = Categoria.objects.filter(usuario=request.user)
    return render(request, 'core/categoria_list.html', {'categorias': categorias})


@login_required
def categoria_create(request):
    if request.method == 'POST':
        form = CategoriaForm(request.user, request.POST)
        if form.is_valid():
            categoria = form.save(commit=False)
            categoria.usuario = request.user
            categoria.save()
            messages.success(request, '📁 Categoria criada com sucesso!')
            return redirect('categoria_list')
    else:
        form = CategoriaForm(request.user)
    
    return render(request, 'core/categoria_form.html', {'form': form, 'titulo': 'Nova Categoria'})


@login_required
def categoria_update(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)
    if request.method == 'POST':
        form = CategoriaForm(request.user, request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, '✏️ Categoria atualizada com sucesso!')
            return redirect('categoria_list')
    else:
        form = CategoriaForm(request.user, instance=categoria)
    
    return render(request, 'core/categoria_form.html', {'form': form, 'titulo': 'Editar Categoria'})


@login_required
def categoria_delete(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)
    
    # Verificar se a categoria tem transações associadas
    tem_transacoes = Transacao.objects.filter(categoria=categoria).exists()
    
    if request.method == 'POST':
        if tem_transacoes:
            messages.error(request, '❌ Não é possível excluir esta categoria pois existem transações associadas a ela.')
        else:
            categoria.delete()
            messages.success(request, '🗑️ Categoria excluída com sucesso!')
        return redirect('categoria_list')
    
    return render(request, 'core/confirm_delete.html', {
        'obj': categoria, 
        'tipo': 'categoria',
        'tem_transacoes': tem_transacoes
    })


# ==================== RELATÓRIOS ====================
@login_required
def relatorios(request):
    hoje = timezone.now().date()
    
    # Dados para o gráfico de patrimônio (últimos 12 meses) - VALORES ACUMULADOS
    patrimonio_historico = []
    
    for i in range(11, -1, -1):
        data_ref = hoje - timedelta(days=30*i)
        data_ref = data_ref.replace(day=1)
        
        # Calcular último dia do mês de referência
        if data_ref.month == 12:
            ultimo_dia_ref = date(data_ref.year, 12, 31)
        else:
            ultimo_dia_ref = (data_ref + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        receitas_ate = Transacao.objects.filter(
            usuario=request.user,
            data__lte=ultimo_dia_ref,
            categoria__tipo='RECEITA',
            status='PAGO'
        ).aggregate(total=Sum('valor'))['total'] or 0
        
        despesas_ate = Transacao.objects.filter(
            usuario=request.user,
            data__lte=ultimo_dia_ref,
            categoria__tipo='DESPESA',
            status='PAGO'
        ).aggregate(total=Sum('valor'))['total'] or 0
        
        patrimonio_historico.append({
            'mes': data_ref.strftime('%b/%Y'),
            'valor': float(receitas_ate) - float(despesas_ate),
            'receitas': float(receitas_ate),
            'despesas': float(despesas_ate)
        })
    
    # Patrimônio total atual
    todas_receitas = Transacao.objects.filter(
        usuario=request.user,
        categoria__tipo='RECEITA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    todas_despesas = Transacao.objects.filter(
        usuario=request.user,
        categoria__tipo='DESPESA',
        status='PAGO'
    ).aggregate(total=Sum('valor'))['total'] or 0
    
    patrimonio_atual = float(todas_receitas) - float(todas_despesas)
    
    # GARANTIR QUE O ÚLTIMO VALOR DO GRÁFICO É EXATAMENTE O PATRIMÔNIO ATUAL
    if patrimonio_historico:
        patrimonio_historico[-1]['valor'] = patrimonio_atual
    
    # Calcular patrimônio inicial e variação
    patrimonio_inicial = patrimonio_historico[0]['valor'] if patrimonio_historico else 0
    variacao = patrimonio_atual - patrimonio_inicial
    
    # Últimas transações para mostrar
    ultimas_transacoes = Transacao.objects.filter(
        usuario=request.user
    ).select_related('categoria').order_by('-data')[:15]
    
    context = {
        'patrimonio_historico': patrimonio_historico,
        'ultimas_transacoes': ultimas_transacoes,
        'patrimonio_atual': patrimonio_atual,
        'patrimonio_inicial': patrimonio_inicial,
        'variacao': variacao,
    }
    return render(request, 'core/relatorios.html', context)

# ==================== API PARA CATEGORIAS FIXAS ====================
@login_required
@csrf_exempt
def criar_categorias_fixas_api(request):
    """Endpoint para criar categorias fixas via AJAX"""
    if request.method == 'POST':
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
        
        criadas = 0
        existentes = 0
        
        for cat in categorias_fixas:
            obj, created = Categoria.objects.get_or_create(
                nome=cat['nome'],
                usuario=request.user,
                defaults={
                    'tipo': cat['tipo'],
                    'cor': cat['cor'],
                    'fixa': True
                }
            )
            if created:
                criadas += 1
            else:
                existentes += 1
        
        return JsonResponse({
            'success': True,
            'message': f'✅ {criadas} categorias criadas! {existentes} já existiam.',
            'criadas': criadas,
            'existentes': existentes
        })
    
    return JsonResponse({'success': False, 'message': 'Método não permitido'}, status=405)