# tela_idoso.py - COMPLETO E ATUALIZADO
import flet as ft
from sistema_notificacoes import criar_badge_notificacoes, mostrar_tela_notificacoes, adicionar_notificacao
from datetime import datetime

def obter_texto_frequencia(freq):
    """Função auxiliar para obter texto da frequência"""
    frequencias = {
        "unica": "⚠️ Atividade Única",
        "diaria": "🔄 Atividade Diária", 
        "semanal": "📅 Atividade Semanal",
        "mensal": "🗓️ Atividade Mensal"
    }
    return frequencias.get(freq, "⚠️ Atividade Única")

def obter_status_tarefa(status):
    """Função auxiliar para obter texto do status"""
    status_map = {
        "pendente": "⏳ Pendente",
        "concluida": "✅ Concluída",
        "atrasada": "🔴 Atrasada"
    }
    return status_map.get(status, "⏳ Pendente")

def obter_cor_status(status):
    """✅ NOVO: Retorna a cor baseada no status da tarefa"""
    cores = {
        "pendente": ft.Colors.ORANGE,
        "concluida": ft.Colors.GREEN,
        "atrasada": ft.Colors.RED
    }
    return cores.get(status, ft.Colors.GREY)

def mostrar_tela_idoso(page: ft.Page, usuario):
    try:
        # Filtra tarefas atribuídas a este idoso
        tarefas_do_idoso = [
            tarefa for tarefa in page.tarefas 
            if tarefa["nome_idoso"].lower() == usuario["nome"].lower()
        ]

        # Ordena por data mais próxima e status (atrasadas primeiro)
        tarefas_do_idoso.sort(key=lambda x: (
            0 if x['status'] == 'atrasada' else 1 if x['status'] == 'pendente' else 2,
            datetime.strptime(x["data"], "%d/%m/%Y")
        ))

        def marcar_como_concluida(tarefa_id):
            """Marca uma tarefa como concluída"""
            for tarefa in page.tarefas:
                if tarefa["id"] == tarefa_id:
                    tarefa["status"] = "concluida"
                    tarefa["data_conclusao"] = datetime.now().strftime("%d/%m/%Y %H:%M")
                    
                    # ✅ NOTIFICA O CUIDADOR
                    adicionar_notificacao(
                        page,
                        tipo="tarefa_concluida",
                        mensagem=f"✅ {usuario['nome']} concluiu: {tarefa['descricao']}",
                        usuario_destino=tarefa["usuario"],  # Notifica o cuidador
                        tarefa=tarefa
                    )
                    
                    page.snack_bar = ft.SnackBar(
                        ft.Text("✅ Atividade marcada como concluída!"),
                        open=True,
                        bgcolor=ft.Colors.GREEN
                    )
                    break
            
            # Recarrega a tela para mostrar as atualizações
            mostrar_tela_idoso(page, usuario)

        def marcar_como_pendente(tarefa_id):
            """Marca uma tarefa como pendente"""
            for tarefa in page.tarefas:
                if tarefa["id"] == tarefa_id:
                    tarefa["status"] = "pendente"
                    tarefa["data_conclusao"] = None
                    
                    page.snack_bar = ft.SnackBar(
                        ft.Text("🔄 Atividade marcada como pendente!"),
                        open=True,
                        bgcolor=ft.Colors.ORANGE
                    )
                    break
            
            # Recarrega a tela para mostrar as atualizações
            mostrar_tela_idoso(page, usuario)

        def home(e):
            mostrar_tela_idoso(page, usuario)

        def abrir_notificacoes(e):
            mostrar_tela_notificacoes(page, usuario)

        def ferramentas(e):
            page.snack_bar = ft.SnackBar(ft.Text("Ferramentas: em breve!"), open=True)
            page.update()

        def voltar_ao_login(e):
            from tela_login import mostrar_login
            mostrar_login(e.page)

        # BOTÃO DE NOTIFICAÇÕES COM BADGE
        botao_notificacoes = criar_badge_notificacoes(page, usuario, abrir_notificacoes)

        bottom = ft.BottomAppBar(
            content=ft.Row([
                ft.IconButton(ft.Icons.HOME, on_click=home),
                botao_notificacoes,
                ft.IconButton(ft.Icons.SETTINGS, on_click=ferramentas),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND),
            bgcolor=ft.Colors.WHITE
        )

        # Componente para exibir tarefas
        if tarefas_do_idoso:
            lista_tarefas = ft.Column([
                ft.Container(
                    ft.Column([
                        # LINHA 1: Descrição e Status
                        ft.Row([
                            ft.Text(f"📋 {tarefa['descricao']}", size=16, weight="bold", expand=True),
                            ft.Text(
                                obter_status_tarefa(tarefa['status']), 
                                size=12, 
                                color=obter_cor_status(tarefa['status'])  # ✅ COR DINÂMICA
                            )
                        ]),
                        
                        # LINHA 2: Agendamento
                        ft.Text(f"📅 {tarefa['agendamento_completo']}", size=14, color=ft.Colors.BLUE_700),
                        
                        # LINHA 3: Cuidador e Frequência
                        ft.Row([
                            ft.Text(f"👤 Cuidador: {tarefa.get('usuario', 'Não identificado')}", size=12, expand=True),
                            ft.Text(f"🔄 {obter_texto_frequencia(tarefa['frequencia'])}", size=11, color=ft.Colors.GREY_700),
                        ]),
                        
                        # LINHA 4: Data de conclusão (se existir)
                        ft.Text(f"✅ Concluída em: {tarefa['data_conclusao']}", size=11, color=ft.Colors.GREEN) 
                        if tarefa['status'] == 'concluida' and tarefa['data_conclusao'] else ft.Container(height=0),
                        
                        # ✅ NOVO: Alertas especiais para tarefas atrasadas
                        ft.Container(
                            ft.Row([
                                ft.Icon(ft.Icons.WARNING, size=16, color=ft.Colors.RED),
                                ft.Text("ATRASADA - Por favor, realize esta atividade!", size=12, color=ft.Colors.RED, weight="bold"),
                            ]),
                            padding=ft.padding.all(8),
                            margin=ft.margin.only(top=5),
                            bgcolor=ft.Colors.RED_50,
                            border_radius=8
                        ) if tarefa['status'] == 'atrasada' else ft.Container(height=0),
                        
                        # LINHA 5: BOTÕES DE AÇÃO
                        ft.Row([
                            # Botão "Marcar como Concluída" (só aparece se pendente ou atrasada)
                            ft.ElevatedButton(
                                "✅ Marcar como Feita",
                                on_click=lambda e, t_id=tarefa['id']: marcar_como_concluida(t_id),
                                style=ft.ButtonStyle(
                                    color=ft.Colors.WHITE,
                                    bgcolor=ft.Colors.GREEN
                                )
                            ) if tarefa['status'] in ['pendente', 'atrasada'] else ft.Container(width=0),
                            
                            # Botão "Marcar como Pendente" (só aparece se concluída)
                            ft.OutlinedButton(
                                "↩️ Marcar como Não Feita",
                                on_click=lambda e, t_id=tarefa['id']: marcar_como_pendente(t_id),
                                style=ft.ButtonStyle(
                                    color=ft.Colors.RED
                                )
                            ) if tarefa['status'] == 'concluida' else ft.Container(width=0)
                        ], alignment=ft.MainAxisAlignment.CENTER) if tarefa['status'] in ['pendente', 'concluida', 'atrasada'] else ft.Container(height=0)
                    ]),
                    padding=15,
                    margin=ft.margin.only(bottom=10),
                    border=ft.border.all(
                        2, 
                        ft.Colors.GREEN_300 if tarefa['status'] == 'concluida' else 
                        ft.Colors.RED_300 if tarefa['status'] == 'atrasada' else 
                        ft.Colors.BLUE_100
                    ),
                    border_radius=10,
                    bgcolor=ft.Colors.GREEN_50 if tarefa['status'] == 'concluida' else 
                            ft.Colors.RED_50 if tarefa['status'] == 'atrasada' else 
                            ft.Colors.BLUE_50
                )
                for tarefa in tarefas_do_idoso
            ], scroll="adaptive")
        else:
            lista_tarefas = ft.Container(
                ft.Column([
                    ft.Icon(ft.Icons.CALENDAR_TODAY, size=48, color=ft.Colors.GREY),
                    ft.Text("Nenhuma atividade agendada", size=16, color=ft.Colors.GREY),
                    ft.Text("Aguarde seu cuidador agendar atividades para você", size=14, color=ft.Colors.GREY_600),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=40,
                alignment=ft.alignment.center
            )

        # ✅ NOVO: Estatísticas rápidas
        total_tarefas = len(tarefas_do_idoso)
        tarefas_concluidas = len([t for t in tarefas_do_idoso if t['status'] == 'concluida'])
        tarefas_pendentes = len([t for t in tarefas_do_idoso if t['status'] == 'pendente'])
        tarefas_atrasadas = len([t for t in tarefas_do_idoso if t['status'] == 'atrasada'])

        # Card de estatísticas (só mostra se houver tarefas)
        card_estatisticas = ft.Container(
            ft.Column([
                ft.Text("📊 Suas Estatísticas", size=16, weight="bold"),
                ft.Row([
                    ft.Column([
                        ft.Text(str(total_tarefas), size=20, weight="bold", color=ft.Colors.BLUE),
                        ft.Text("Total", size=12, color=ft.Colors.GREY)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.VerticalDivider(),
                    ft.Column([
                        ft.Text(str(tarefas_concluidas), size=20, weight="bold", color=ft.Colors.GREEN),
                        ft.Text("Concluídas", size=12, color=ft.Colors.GREY)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.VerticalDivider(),
                    ft.Column([
                        ft.Text(str(tarefas_pendentes), size=20, weight="bold", color=ft.Colors.ORANGE),
                        ft.Text("Pendentes", size=12, color=ft.Colors.GREY)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.VerticalDivider(),
                    ft.Column([
                        ft.Text(str(tarefas_atrasadas), size=20, weight="bold", color=ft.Colors.RED),
                        ft.Text("Atrasadas", size=12, color=ft.Colors.GREY)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ], alignment=ft.MainAxisAlignment.SPACE_EVENLY)
            ]),
            padding=15,
            margin=ft.margin.only(bottom=15),
            border=ft.border.all(1, ft.Colors.GREY_300),
            border_radius=10,
            bgcolor=ft.Colors.WHITE
        ) if total_tarefas > 0 else ft.Container(height=0)

        page.clean()
        page.add(
            ft.Column([
                ft.Container(
                    ft.Text(f"Olá, {usuario.get('nome', 'Idoso')}! 👴", size=20, color=ft.Colors.WHITE),
                    bgcolor=ft.Colors.GREEN,
                    padding=20,
                    alignment=ft.alignment.center
                ),
                
                # ✅ NOVO: Card de estatísticas
                card_estatisticas,
                
                ft.Container(
                    ft.Text("Suas Atividades Agendadas", size=18, weight="bold"),
                    margin=ft.margin.only(top=10, bottom=10)
                ),
                
                lista_tarefas,
                
                ft.TextButton("Sair", on_click=voltar_ao_login)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)
        )
        page.bottom_app_bar = bottom
        page.update()

    except Exception as ex:
        page.clean()
        page.add(
            ft.Column([
                ft.Text("❌ Erro ao carregar atividades", color=ft.Colors.RED, size=20),
                ft.Text(str(ex), size=14, selectable=True),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)
        )
        page.update()