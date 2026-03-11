// main.js - JavaScript personalizado para o MeuDinheiro

// Aguarda o DOM carregar
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 MeuDinheiro carregado com sucesso!');
    
    // Inicializar tooltips do Bootstrap
    initializeTooltips();
    
    // Configurar máscaras de input
    setupInputMasks();
    
    // Configurar confirmações de exclusão
    setupDeleteConfirmations();
    
    // Animar cards no dashboard
    animateCards();
    
    // Configurar auto-complete para busca
    setupSearchFilters();
    
    // Configurar preview de cores
    setupColorPreview();
    
    // Inicializar selects com busca
    initializeSelectSearch();
});

// Inicializar tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Configurar máscaras para inputs
function setupInputMasks() {
    // Máscara para valores monetários
    const valorInputs = document.querySelectorAll('input[type="number"][step="0.01"]');
    valorInputs.forEach(input => {
        input.addEventListener('blur', function(e) {
            let valor = parseFloat(this.value) || 0;
            this.value = valor.toFixed(2);
        });
        
        // Formatar enquanto digita
        input.addEventListener('input', function(e) {
            let valor = this.value.replace(/[^\d]/g, '');
            if (valor) {
                valor = (parseInt(valor) / 100).toFixed(2);
                this.value = valor;
            }
        });
    });
    
    // Máscara para data
    const dataInputs = document.querySelectorAll('input[type="date"]');
    dataInputs.forEach(input => {
        // Se for input text, adicionar máscara
        if (input.type === 'text') {
            input.addEventListener('keyup', function(e) {
                let value = this.value.replace(/\D/g, '');
                if (value.length >= 2 && value.length <= 4) {
                    this.value = value.substr(0,2) + '/' + value.substr(2);
                } else if (value.length > 4) {
                    this.value = value.substr(0,2) + '/' + value.substr(2,2) + '/' + value.substr(4,4);
                }
            });
        }
    });
}

// Configurar confirmações de exclusão
function setupDeleteConfirmations() {
    const deleteButtons = document.querySelectorAll('.btn-delete, [data-confirm]');
    
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            const itemName = this.getAttribute('data-item') || 'item';
            const message = `Tem certeza que deseja excluir ${itemName}? Esta ação não pode ser desfeita.`;
            
            if (confirm(message)) {
                if (this.tagName === 'A') {
                    window.location.href = this.href;
                } else if (this.tagName === 'BUTTON' && this.form) {
                    this.form.submit();
                }
            }
        });
    });
}

// Animar cards no dashboard
function animateCards() {
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        setTimeout(() => {
            card.classList.add('fade-in');
        }, index * 100);
    });
}

// Configurar filtros de busca
function setupSearchFilters() {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keyup', function() {
            const filter = this.value.toLowerCase();
            const rows = document.querySelectorAll('tbody tr');
            
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.indexOf(filter) > -1 ? '' : 'none';
            });
            
            // Mostrar mensagem se não encontrar resultados
            const visibleRows = document.querySelectorAll('tbody tr:not([style*="display: none"])');
            const emptyMessage = document.getElementById('emptySearchMessage');
            
            if (visibleRows.length === 0) {
                if (!emptyMessage) {
                    const tbody = document.querySelector('tbody');
                    const message = document.createElement('tr');
                    message.id = 'emptySearchMessage';
                    message.innerHTML = '<td colspan="100%" class="text-center py-4"><i class="bi bi-search fs-1 d-block text-muted mb-3"></i><h5 class="text-muted">Nenhum resultado encontrado</h5></td>';
                    tbody.appendChild(message);
                }
            } else if (emptyMessage) {
                emptyMessage.remove();
            }
        });
    }
}

// Preview de cores em tempo real
function setupColorPreview() {
    const colorInputs = document.querySelectorAll('input[type="color"]');
    colorInputs.forEach(input => {
        const preview = document.getElementById(input.id + 'Preview') || 
                       input.closest('.d-flex')?.querySelector('.color-preview');
        
        if (preview) {
            input.addEventListener('input', function() {
                preview.style.backgroundColor = this.value;
            });
        }
    });
}

// Inicializar busca em selects
function initializeSelectSearch() {
    const selects = document.querySelectorAll('select[data-searchable="true"]');
    selects.forEach(select => {
        // Criar input de busca
        const searchInput = document.createElement('input');
        searchInput.type = 'text';
        searchInput.className = 'form-control mb-2';
        searchInput.placeholder = 'Buscar...';
        
        // Inserir antes do select
        select.parentNode.insertBefore(searchInput, select);
        
        // Filtrar opções
        searchInput.addEventListener('keyup', function() {
            const filter = this.value.toLowerCase();
            const options = select.options;
            
            for (let option of options) {
                const text = option.text.toLowerCase();
                option.style.display = text.indexOf(filter) > -1 ? '' : 'none';
            }
        });
    });
}

// Função para formatar valores monetários
function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Função para formatar data
function formatDate(dateString) {
    const date = new Date(dateString + 'T12:00:00');
    return date.toLocaleDateString('pt-BR');
}

// Função para calcular totais
function calculateTotals() {
    const tables = document.querySelectorAll('table');
    tables.forEach(table => {
        let totalReceitas = 0;
        let totalDespesas = 0;
        
        table.querySelectorAll('tbody tr').forEach(row => {
            const valorCell = row.querySelector('.text-success, .text-danger');
            if (valorCell) {
                const valorTexto = valorCell.textContent.replace('R$', '').replace(/\./g, '').replace(',', '.').trim();
                const valor = parseFloat(valorTexto) || 0;
                
                if (valorCell.classList.contains('text-success')) {
                    totalReceitas += valor;
                } else if (valorCell.classList.contains('text-danger')) {
                    totalDespesas += valor;
                }
            }
        });
        
        // Atualizar rodapé se existir
        const tfoot = table.querySelector('tfoot');
        if (tfoot) {
            const saldoCell = tfoot.querySelector('.saldo-value');
            if (saldoCell) {
                saldoCell.textContent = formatCurrency(totalReceitas - totalDespesas);
            }
        }
    });
}

// Função para exportar tabela para CSV
function exportToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const rows = table.querySelectorAll('tr');
    const csv = [];
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const rowData = [];
        
        cols.forEach(col => {
            let text = col.textContent.trim().replace(/,/g, ';');
            rowData.push('"' + text + '"');
        });
        
        csv.push(rowData.join(','));
    });
    
    const csvContent = csv.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    
    link.href = URL.createObjectURL(blob);
    link.download = filename + '.csv';
    link.click();
}

// Função para imprimir relatório
function printReport(elementId) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <html>
            <head>
                <title>MeuDinheiro - Relatório</title>
                <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
                <style>
                    body { padding: 20px; }
                    @media print {
                        .no-print { display: none; }
                    }
                </style>
            </head>
            <body>
                ${element.outerHTML}
                <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"><\/script>
            </body>
        </html>
    `);
    
    printWindow.document.close();
    printWindow.focus();
    printWindow.print();
}

// Atualizar relógio no dashboard (opcional)
function updateClock() {
    const clockElement = document.getElementById('live-clock');
    if (clockElement) {
        const now = new Date();
        const timeString = now.toLocaleTimeString('pt-BR');
        const dateString = now.toLocaleDateString('pt-BR');
        clockElement.innerHTML = `${dateString} ${timeString}`;
    }
}

// Atualizar a cada segundo
setInterval(updateClock, 1000);

// Exportar funções para uso global
window.meudinheiro = {
    formatCurrency,
    formatDate,
    calculateTotals,
    exportToCSV,
    printReport,
    filterTable: function(inputId, tableId, columnIndex) {
        const input = document.getElementById(inputId);
        const table = document.getElementById(tableId);
        
        if (input && table) {
            input.addEventListener('keyup', function() {
                const filter = this.value.toLowerCase();
                const rows = table.getElementsByTagName('tr');
                
                for (let row of rows) {
                    const cell = row.getElementsByTagName('td')[columnIndex];
                    if (cell) {
                        const textValue = cell.textContent || cell.innerText;
                        row.style.display = textValue.toLowerCase().indexOf(filter) > -1 ? '' : 'none';
                    }
                }
            });
        }
    }
};