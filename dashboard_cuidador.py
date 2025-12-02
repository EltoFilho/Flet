# dashboard_cuidador.py - CORRIGIDO
import flet as ft
from sistema_notificacoes import criar_badge_notificacoes, mostrar_tela_notificacoes
from datetime import datetime, timedelta

def obter_cor_status(status):
    """Retorna a cor baseada no status da tarefa"""
    cores = {
        "pendente": ft.Colors.ORANGE,
        "concluida": ft.Colors.GREEN,
        "atrasada": ft.Colors.RED
    }
    return cores.get(status, ft.Colors.GREY)

def calcular_estatisticas(page, usuario):
    """Calcula todas as estatísticas para o dashboard"""
    # Filtra tarefas do cuidador
    minhas_tarefas = [t for t in page.tarefas if t["usuario"] == usuario["email"]]
    
    if not minhas_tarefas:
        return {
            "total_tarefas": 0,
            "tarefas_concluidas": 0,
            "tarefas_pendentes": 0,
            "tarefas_atrasadas": 0,
            "taxa_conclusao": 0,
            "idosos_ativos": 0,
            "tarefas_semana": 0,
            "tarefas_hoje": 0,
            "idosos_lista": [],
            "tarefas_por_idoso": {},
            "tarefas_por_dia": {},
            "tarefas_recentes": []
        }
    
    # Estatísticas básicas
    total_tarefas = len(minhas_tarefas)
    tarefas_concluidas = len([t for t in minhas_tarefas if t["status"] == "concluida"])
    tarefas_pendentes = len([t for t in minhas_tarefas if t["status"] == "pendente"])
    tarefas_atrasadas = len([t for t in minhas_tarefas if t["status"] == "atrasada"])
    taxa_conclusao = (tarefas_concluidas / total_tarefas) * 100 if total_tarefas > 0 else 0
    
    # Idosos únicos
    idosos_unicos = list(set([t["nome_idoso"] for t in minhas_tarefas]))
    idosos_ativos = len(idosos_unicos)
    
    # Tarefas da semana
    hoje = datetime.now()
    uma_semana_atras = hoje - timedelta(days=7)
    tarefas_semana = len([
        t for t in minhas_tarefas 
        if datetime.strptime(t["data_criacao"].split()[0], "%d/%m/%Y") >= uma_semana_atras
    ])
    
    # Tarefas de hoje
    tarefas_hoje = len([
        t for t in minhas_tarefas 
        if datetime.strptime(t["data"], "%d/%m/%Y").date() == hoje.date()
    ])
    
    # Tarefas por idoso
    tarefas_por_idoso = {}
    for idoso in idosos_unicos:
        tarefas_idoso = [t for t in minhas_tarefas if t["nome_idoso"] == idoso]
        tarefas_por_idoso[idoso] = {
            "total": len(tarefas_idoso),
            "concluidas": len([t for t in tarefas_idoso if t["status"] == "concluida"]),
            "pendentes": len([t for t in tarefas_idoso if t["status"] == "pendente"]),
            "atrasadas": len([t for t in tarefas_idoso if t["status"] == "atrasada"])
        }
    
    # Tarefas por dia (últimos 7 dias)
    tarefas_por_dia = {}
    for i in range(7):
        data = (hoje - timedelta(days=i)).strftime("%d/%m/%Y")
        tarefas_dia = len([t for t in minhas_tarefas if t["data"] == data])
        tarefas_por_dia[data] = tarefas_dia
    
    # Tarefas recentes (últimas 5)
    tarefas_recentes = sorted(
        minhas_tarefas, 
        key=lambda x: datetime.strptime(x["data_criacao"], "%d/%m/%Y %H:%M"), 
        reverse=True
    )[:5]
    
    return {
        "total_tarefas": total_tarefas,
        "tarefas_concluidas": tarefas_concluidas,
        "tarefas_pendentes": tarefas_pendentes,
        "tarefas_atrasadas": tarefas_atrasadas,
        "taxa_conclusao": taxa_conclusao,
        "idosos_ativos": idosos_ativos,
        "tarefas_semana": tarefas_semana,
        "tarefas_hoje": tarefas_hoje,
        "idosos_lista": idosos_unicos,
        "tarefas_por_idoso": tarefas_por_idoso,
        "tarefas_por_dia": tarefas_por_dia,
        "tarefas_recentes": tarefas_recentes
    }

def criar_card_metricas(titulo, valor, icone, cor, subtitulo=""):
    """Cria um card de métricas para o dashboard"""
    return ft.Container(
        ft.Column([
            ft.Row([
                ft.Icon(icone, color=cor, size=24),
                ft.Text(titulo, size=14, color=ft.Colors.GREY_700, weight="bold")
            ]),
            ft.Text(str(valor), size=28, weight="bold", color=cor),
            ft.Text(subtitulo, size=12, color=ft.Colors.GREY_600) if subtitulo else ft.Container(height=0)
        ], spacing=5),
        padding=20,
        margin=ft.margin.all(5),
        border=ft.border.all(1, ft.Colors.GREY_300),
        border_radius=10,
        bgcolor=ft.Colors.WHITE,
        expand=True
    )

def criar_grafico_barras(tarefas_por_dia):
    """Cria um gráfico de barras simples para tarefas por dia"""
    if not tarefas_por_dia:
        return ft.Container(
            ft.Column([
                ft.Icon(ft.Icons.BAR_CHART, size=48, color=ft.Colors.GREY),
                ft.Text("Sem dados suficientes", size=14, color=ft.Colors.GREY),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=20,
            alignment=ft.alignment.center
        )
    
    # Ordena por data
    dias_ordenados = sorted(tarefas_por_dia.keys(), 
                           key=lambda x: datetime.strptime(x, "%d/%m/%Y"))
    
    # Pega apenas os últimos 7 dias
    ultimos_7_dias = dias_ordenados[-7:] if len(dias_ordenados) > 7 else dias_ordenados
    
    barras = []
    for dia in ultimos_7_dias:
        valor = tarefas_por_dia[dia]
        altura = min(valor * 20, 100)  # Normaliza a altura
        label_dia = datetime.strptime(dia, "%d/%m/%Y").strftime("%d/%m")
        
        barras.append(
            ft.Column([
                ft.Text(str(valor), size=12, weight="bold"),
                ft.Container(
                    width=30,
                    height=altura,
                    bgcolor=ft.Colors.BLUE_400,
                    border_radius=5
                ),
                ft.Text(label_dia, size=10)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5)
        )
    
    return ft.Container(
        ft.Column([
            ft.Text("Tarefas nos Últimos Dias", size=16, weight="bold"),
            ft.Row(barras, alignment=ft.MainAxisAlignment.SPACE_EVENLY),
        ], spacing=15),
        padding=20,
        margin=ft.margin.all(5),
        border=ft.border.all(1, ft.Colors.GREY_300),
        border_radius=10,
        bgcolor=ft.Colors.WHITE
    )

def mostrar_dashboard(page: ft.Page, usuario):
    try:
        # Calcula estatísticas
        stats = calcular_estatisticas(page, usuario)
        
        def home(e):
            mostrar_dashboard(page, usuario)

        def abrir_crud(e):
            from tela_crud import mostrar_crud
            mostrar_crud(page, usuario)

        def abrir_notificacoes(e):
            mostrar_tela_notificacoes(page, usuario)

        def ferramentas(e):
            page.snack_bar = ft.SnackBar(ft.Text("Ferramentas: em breve!"), open=True)
            page.update()

        def voltar_ao_login(e):
            from tela_login import mostrar_login
            mostrar_login(e.page)

        def atualizar_dashboard(e):
            mostrar_dashboard(page, usuario)

        # BOTÃO DE NOTIFICAÇÕES COM BADGE
        botao_notificacoes = criar_badge_notificacoes(page, usuario, abrir_notificacoes)

        bottom = ft.BottomAppBar(
            content=ft.Row([
                ft.IconButton(ft.Icons.HOME, on_click=home),
                ft.IconButton(ft.Icons.ADD_TASK, on_click=abrir_crud),
                botao_notificacoes,
                ft.IconButton(ft.Icons.REFRESH, on_click=atualizar_dashboard),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND),
            bgcolor=ft.Colors.WHITE
        )

        # CARDS DE MÉTRICAS PRINCIPAIS
        cards_superiores = ft.Row([
            criar_card_metricas(
                "Total de Tarefas", 
                stats["total_tarefas"], 
                ft.Icons.ASSIGNMENT, 
                ft.Colors.BLUE
            ),
            criar_card_metricas(
                "Taxa de Conclusão", 
                f"{stats['taxa_conclusao']:.1f}%", 
                ft.Icons.CHECK_CIRCLE, 
                ft.Colors.GREEN
            ),
        ])

        cards_meio = ft.Row([
            criar_card_metricas(
                "Tarefas Hoje", 
                stats["tarefas_hoje"], 
                ft.Icons.TODAY, 
                ft.Colors.ORANGE
            ),
            criar_card_metricas(
                "Idosos Ativos", 
                stats["idosos_ativos"], 
                ft.Icons.PEOPLE, 
                ft.Colors.PURPLE
            ),
        ])

        cards_inferiores = ft.Row([
            criar_card_metricas(
                "Concluídas", 
                stats["tarefas_concluidas"], 
                ft.Icons.CHECK, 
                ft.Colors.GREEN,
                f"{stats['tarefas_concluidas']}/{stats['total_tarefas']}"
            ),
            criar_card_metricas(
                "Pendentes", 
                stats["tarefas_pendentes"], 
                ft.Icons.PENDING, 
                ft.Colors.ORANGE,
                f"{stats['tarefas_pendentes']}/{stats['total_tarefas']}"
            ),
            criar_card_metricas(
                "Atrasadas", 
                stats["tarefas_atrasadas"], 
                ft.Icons.WARNING, 
                ft.Colors.RED,
                f"{stats['tarefas_atrasadas']}/{stats['total_tarefas']}"
            ),
        ])

        # GRÁFICO DE BARRAS
        grafico_barras = criar_grafico_barras(stats["tarefas_por_dia"])

        # LISTA DE IDOSOS E ESTATÍSTICAS
        lista_idosos_content = []
        lista_idosos_content.append(ft.Text("Desempenho por Idoso", size=16, weight="bold"))
        
        if stats["idosos_lista"]:
            for idoso in stats["idosos_lista"]:
                lista_idosos_content.append(
                    ft.Container(
                        ft.Column([
                            ft.Row([
                                ft.Text(f"👴 {idoso}", size=14, weight="bold", expand=True),
                                ft.Text(f"{stats['tarefas_por_idoso'][idoso]['concluidas']}/{stats['tarefas_por_idoso'][idoso]['total']}", 
                                       size=12, 
                                       color=ft.Colors.GREEN if stats['tarefas_por_idoso'][idoso]['concluidas'] == stats['tarefas_por_idoso'][idoso]['total'] else ft.Colors.ORANGE)
                            ]),
                            ft.Row([
                                ft.Container(
                                    content=ft.Text("✅", size=10),
                                    margin=ft.margin.only(right=5)
                                ),
                                ft.Text(f"Concluídas: {stats['tarefas_por_idoso'][idoso]['concluidas']}", size=10, color=ft.Colors.GREEN, expand=True),
                                ft.Container(
                                    content=ft.Text("⏳", size=10),
                                    margin=ft.margin.only(right=5)
                                ),
                                ft.Text(f"Pendentes: {stats['tarefas_por_idoso'][idoso]['pendentes']}", size=10, color=ft.Colors.ORANGE, expand=True),
                                ft.Container(
                                    content=ft.Text("🔴", size=10),
                                    margin=ft.margin.only(right=5)
                                ),
                                ft.Text(f"Atrasadas: {stats['tarefas_por_idoso'][idoso]['atrasadas']}", size=10, color=ft.Colors.RED, expand=True),
                            ])
                        ]),
                        padding=10,
                        margin=ft.margin.only(bottom=5),
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=8,
                        bgcolor=ft.Colors.WHITE
                    )
                )
        else:
            lista_idosos_content.append(
                ft.Container(
                    ft.Column([
                        ft.Icon(ft.Icons.PEOPLE_OUTLINE, size=32, color=ft.Colors.GREY),
                        ft.Text("Nenhum idoso ativo", size=14, color=ft.Colors.GREY),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=20,
                    alignment=ft.alignment.center
                )
            )

        lista_idosos = ft.Container(
            ft.Column(lista_idosos_content, spacing=10),
            padding=15,
            margin=ft.margin.all(5),
            border=ft.border.all(1, ft.Colors.GREY_300),
            border_radius=10,
            bgcolor=ft.Colors.WHITE
        )

        # TAREFAS RECENTES
        tarefas_recentes_content = []
        tarefas_recentes_content.append(ft.Text("Tarefas Recentes", size=16, weight="bold"))
        
        if stats["tarefas_recentes"]:
            for tarefa in stats["tarefas_recentes"]:
                tarefas_recentes_content.append(
                    ft.Container(
                        ft.Row([
                            ft.Icon(
                                ft.Icons.CHECK_CIRCLE if tarefa["status"] == "concluida" else 
                                ft.Icons.PENDING_ACTIONS if tarefa["status"] == "pendente" else 
                                ft.Icons.WARNING,
                                color=obter_cor_status(tarefa["status"]),
                                size=20
                            ),
                            ft.Column([
                                ft.Text(tarefa["descricao"], size=12, weight="bold"),
                                ft.Text(f"👴 {tarefa['nome_idoso']} • {tarefa['data']}", size=10, color=ft.Colors.GREY_600),
                            ], expand=True),
                        ]),
                        padding=10,
                        margin=ft.margin.only(bottom=5),
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=8,
                        bgcolor=ft.Colors.WHITE
                    )
                )
        else:
            tarefas_recentes_content.append(
                ft.Container(
                    ft.Column([
                        ft.Icon(ft.Icons.ASSIGNMENT_LATE, size=32, color=ft.Colors.GREY),
                        ft.Text("Nenhuma tarefa recente", size=14, color=ft.Colors.GREY),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=20,
                    alignment=ft.alignment.center
                )
            )

        tarefas_recentes = ft.Container(
            ft.Column(tarefas_recentes_content, spacing=10),
            padding=15,
            margin=ft.margin.all(5),
            border=ft.border.all(1, ft.Colors.GREY_300),
            border_radius=10,
            bgcolor=ft.Colors.WHITE
        )

        page.clean()
        page.add(
            ft.Column([
                # HEADER
                ft.Container(
                    ft.Row([
                        ft.Column([
                            ft.Text(f"Dashboard - Cuidador {usuario.get('nome', 'Usuário')}", 
                                   size=20, weight="bold", color=ft.Colors.WHITE),
                            ft.Text("Visão geral das atividades", size=14, color=ft.Colors.WHITE70),
                        ], expand=True),
                        ft.IconButton(
                            ft.Icons.REFRESH,
                            on_click=atualizar_dashboard,
                            icon_color=ft.Colors.WHITE
                        )
                    ]),
                    padding=20,
                    bgcolor=ft.Colors.BLUE,
                    border_radius=ft.border_radius.only(bottom_left=10, bottom_right=10)
                ),
                
                # CONTEÚDO PRINCIPAL
                ft.Column([
                    cards_superiores,
                    cards_meio,
                    cards_inferiores,
                    
                    ft.Row([
                        grafico_barras,
                        lista_idosos,
                    ]),
                    
                    tarefas_recentes,
                    
                    ft.Row([
                        ft.ElevatedButton(
                            "📅 Gerenciar Tarefas",
                            on_click=abrir_crud,
                            style=ft.ButtonStyle(
                                color=ft.Colors.WHITE,
                                bgcolor=ft.Colors.BLUE,
                                padding=ft.padding.symmetric(horizontal=20, vertical=15)
                            ),
                            expand=True
                        ),
                    ]),
                    
                    ft.TextButton("Sair", on_click=voltar_ao_login)
                ], scroll="adaptive", spacing=15)
            ])
        )
        page.bottom_app_bar = bottom
        page.update()

    except Exception as ex:
        page.clean()
        page.add(
            ft.Column([
                ft.Text("❌ Erro ao carregar dashboard", color=ft.Colors.RED, size=20),
                ft.Text(str(ex), size=14, selectable=True),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)
        )
        page.update()