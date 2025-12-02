# sistema_notificacoes.py - ATUALIZADO COM LEMBRETES AUTOMÁTICOS
import flet as ft
from datetime import datetime, timedelta
import threading
import time

def adicionar_notificacao(page, tipo, mensagem, usuario_destino=None, tarefa=None):
    """
    Adiciona uma nova notificação ao sistema
    Tipos: "tarefa_nova", "tarefa_concluida", "lembrete", "sistema", "alerta"
    """
    notificacao = {
        "id": len(page.notificacoes) + 1,
        "tipo": tipo,
        "mensagem": mensagem,
        "usuario_destino": usuario_destino,
        "tarefa": tarefa,
        "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "lida": False
    }
    
    page.notificacoes.append(notificacao)
    return notificacao

def obter_notificacoes_usuario(page, usuario_email):
    """Obtém notificações específicas para um usuário"""
    return [
        notif for notif in page.notificacoes 
        if notif["usuario_destino"] is None or notif["usuario_destino"] == usuario_email
    ]

def obter_notificacoes_nao_lidas(page, usuario_email):
    """Obtém notificações não lidas de um usuário"""
    notificacoes = obter_notificacoes_usuario(page, usuario_email)
    return [notif for notif in notificacoes if not notif["lida"]]

def marcar_como_lida(page, notificacao_id):
    """Marca uma notificação como lida"""
    for notif in page.notificacoes:
        if notif["id"] == notificacao_id:
            notif["lida"] = True
            break

def marcar_todas_como_lidas(page, usuario_email):
    """Marca todas as notificações do usuário como lidas"""
    for notif in page.notificacoes:
        if notif["usuario_destino"] == usuario_email and not notif["lida"]:
            notif["lida"] = True

def criar_badge_notificacoes(page, usuario, callback=None):
    """Cria um botão de notificações com contador"""
    notificacoes_nao_lidas = obter_notificacoes_nao_lidas(page, usuario["email"])
    count = len(notificacoes_nao_lidas)
    
    if count > 0:
        return ft.Row([
            ft.IconButton(ft.Icons.NOTIFICATIONS, on_click=callback),
            ft.Container(
                content=ft.Text(
                    str(count),
                    size=12,
                    color=ft.Colors.WHITE,
                    weight="bold"
                ),
                bgcolor=ft.Colors.RED,
                border_radius=12,
                padding=ft.padding.all(4),
                width=20,
                height=20,
                alignment=ft.alignment.center,
            )
        ], spacing=0)
    else:
        return ft.IconButton(ft.Icons.NOTIFICATIONS_OUTLINED, on_click=callback)

# ✅ NOVO: Sistema de Lembretes Automáticos
def iniciar_sistema_lembretes(page):
    """Inicia o sistema de lembretes automáticos em uma thread separada"""
    def verificar_lembretes():
        while True:
            try:
                # Verifica a cada 30 segundos
                time.sleep(30)
                
                # Verifica tarefas próximas (próximas 2 horas)
                verificar_tarefas_proximas(page)
                
                # Verifica tarefas recorrentes
                verificar_tarefas_recorrentes(page)
                
                # Verifica tarefas atrasadas
                verificar_tarefas_atrasadas(page)
                
            except Exception as e:
                print(f"Erro no sistema de lembretes: {e}")
    
    # Inicia a thread de lembretes
    thread = threading.Thread(target=verificar_lembretes, daemon=True)
    thread.start()

def verificar_tarefas_proximas(page):
    """Verifica tarefas que estão próximas do horário (próximas 2 horas)"""
    agora = datetime.now()
    
    for tarefa in page.tarefas:
        if tarefa["status"] != "pendente":
            continue
            
        try:
            # Converte data e horário da tarefa
            data_tarefa = datetime.strptime(tarefa["data"], "%d/%m/%Y")
            horario_tarefa = datetime.strptime(tarefa["horario"], "%H:%M").time()
            data_hora_tarefa = datetime.combine(data_tarefa.date(), horario_tarefa)
            
            # Calcula diferença em horas
            diferenca = data_hora_tarefa - agora
            horas_restantes = diferenca.total_seconds() / 3600
            
            # Se a tarefa está entre 1 e 2 horas no futuro
            if 1 <= horas_restantes <= 2:
                # Encontra o idoso
                idoso = next((u for u in page.usuarios if u["nome"] == tarefa["nome_idoso"]), None)
                if idoso:
                    adicionar_notificacao(
                        page,
                        tipo="alerta",
                        mensagem=f"⏰ Lembrete: {tarefa['descricao']} em {int(horas_restantes)} hora(s)",
                        usuario_destino=idoso["email"],
                        tarefa=tarefa
                    )
                    
        except Exception as e:
            print(f"Erro ao verificar tarefa próxima: {e}")

def verificar_tarefas_recorrentes(page):
    """Verifica e cria tarefas recorrentes (diárias/semanais/mensais)"""
    hoje = datetime.now().strftime("%d/%m/%Y")
    
    for tarefa in page.tarefas[:]:  # Usamos [:] para criar uma cópia
        if tarefa["status"] != "concluida" or tarefa["frequencia"] == "unica":
            continue
            
        try:
            # Verifica se precisa criar nova ocorrência
            data_conclusao = datetime.strptime(tarefa["data_conclusao"], "%d/%m/%Y %H:%M")
            hoje_obj = datetime.now()
            
            if tarefa["frequencia"] == "diaria":
                # Se passou 1 dia desde a conclusão
                if (hoje_obj - data_conclusao).days >= 1:
                    criar_nova_ocorrencia(page, tarefa, hoje)
                    
            elif tarefa["frequencia"] == "semanal":
                # Se passou 1 semana desde a conclusão
                if (hoje_obj - data_conclusao).days >= 7:
                    criar_nova_ocorrencia(page, tarefa, hoje)
                    
            elif tarefa["frequencia"] == "mensal":
                # Se passou 1 mês desde a conclusão
                if (hoje_obj - data_conclusao).days >= 30:
                    criar_nova_ocorrencia(page, tarefa, hoje)
                    
        except Exception as e:
            print(f"Erro ao verificar tarefa recorrente: {e}")

def criar_nova_ocorrencia(page, tarefa_original, nova_data):
    """Cria uma nova ocorrência de tarefa recorrente"""
    # Encontra o maior ID atual
    max_id = max([t.get("id", 0) for t in page.tarefas]) if page.tarefas else 0
    
    nova_tarefa = {
        "id": max_id + 1,
        "nome_idoso": tarefa_original["nome_idoso"],
        "descricao": tarefa_original["descricao"],
        "data": nova_data,
        "horario": tarefa_original["horario"],
        "agendamento_completo": f"{nova_data} às {tarefa_original['horario']}",
        "frequencia": tarefa_original["frequencia"],
        "usuario": tarefa_original["usuario"],
        "data_criacao": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "status": "pendente",
        "data_conclusao": None
    }
    
    page.tarefas.append(nova_tarefa)
    
    # Notifica o idoso
    idoso = next((u for u in page.usuarios if u["nome"] == tarefa_original["nome_idoso"]), None)
    if idoso:
        adicionar_notificacao(
            page,
            tipo="lembrete",
            mensagem=f"🔄 Tarefa recorrente: {tarefa_original['descricao']}",
            usuario_destino=idoso["email"],
            tarefa=nova_tarefa
        )

def verificar_tarefas_atrasadas(page):
    """Verifica tarefas que estão atrasadas"""
    hoje = datetime.now().strftime("%d/%m/%Y")
    
    for tarefa in page.tarefas:
        if tarefa["status"] == "pendente":
            try:
                # Se a data da tarefa já passou
                data_tarefa = datetime.strptime(tarefa["data"], "%d/%m/%Y")
                hoje_obj = datetime.now()
                
                if data_tarefa.date() < hoje_obj.date():
                    # Atualiza status para atrasada
                    tarefa["status"] = "atrasada"
                    
                    # Notifica o cuidador
                    adicionar_notificacao(
                        page,
                        tipo="alerta",
                        mensagem=f"🔴 Tarefa atrasada: {tarefa['descricao']} - {tarefa['nome_idoso']}",
                        usuario_destino=tarefa["usuario"],
                        tarefa=tarefa
                    )
                    
            except Exception as e:
                print(f"Erro ao verificar tarefa atrasada: {e}")

# ... (o resto das funções permanece igual - mostrar_tela_notificacoes, etc.)

def mostrar_tela_notificacoes(page, usuario):
    """Tela para visualizar todas as notificações"""
    notificacoes = obter_notificacoes_usuario(page, usuario["email"])
    notificacoes.reverse()  # Mais recentes primeiro
    
    def voltar(e):
        if usuario["tipo"] == "cuidador":
            from tela_crud import mostrar_crud
            mostrar_crud(page, usuario)
        else:
            from tela_idoso import mostrar_tela_idoso
            mostrar_tela_idoso(page, usuario)
    
    def marcar_todas_lidas(e):
        marcar_todas_como_lidas(page, usuario["email"])
        page.snack_bar = ft.SnackBar(ft.Text("Todas as notificações marcadas como lidas!"), open=True)
        mostrar_tela_notificacoes(page, usuario)
    
    def limpar_todas(e):
        # Remove todas as notificações do usuário
        page.notificacoes = [n for n in page.notificacoes if n["usuario_destino"] != usuario["email"]]
        page.snack_bar = ft.SnackBar(ft.Text("Notificações limpas!"), open=True)
        mostrar_tela_notificacoes(page, usuario)
    
    # Ícones para cada tipo de notificação
    def obter_icone(tipo):
        icones = {
            "tarefa_nova": ft.Icons.ASSIGNMENT_ADDED,
            "tarefa_concluida": ft.Icons.CHECK_CIRCLE,
            "lembrete": ft.Icons.NOTIFICATION_IMPORTANT,
            "sistema": ft.Icons.INFO,
            "alerta": ft.Icons.WARNING  # ✅ NOVO ÍCONE PARA ALERTAS
        }
        return icones.get(tipo, ft.Icons.NOTIFICATIONS)
    
    def obter_cor(tipo):
        cores = {
            "tarefa_nova": ft.Colors.BLUE,
            "tarefa_concluida": ft.Colors.GREEN,
            "lembrete": ft.Colors.ORANGE,
            "sistema": ft.Colors.PURPLE,
            "alerta": ft.Colors.RED  # ✅ NOVA COR PARA ALERTAS
        }
        return cores.get(tipo, ft.Colors.GREY)
    
    if notificacoes:
        lista_notificacoes = ft.Column([
            ft.Container(
                ft.Row([
                    ft.Icon(
                        obter_icone(notif["tipo"]),
                        color=obter_cor(notif["tipo"]),
                        size=24
                    ),
                    ft.Column([
                        ft.Text(notif["mensagem"], size=14, weight="bold" if not notif["lida"] else None),
                        ft.Text(notif["data_hora"], size=12, color=ft.Colors.GREY),
                    ], expand=True),
                    ft.Icon(ft.Icons.CIRCLE, size=8, color=ft.Colors.RED) if not notif["lida"] else ft.Container(width=8)
                ], alignment=ft.MainAxisAlignment.START),
                padding=15,
                margin=ft.margin.only(bottom=5),
                border=ft.border.all(1, ft.Colors.GREY_300 if notif["lida"] else ft.Colors.BLUE_100),
                border_radius=10,
                bgcolor=ft.Colors.WHITE if notif["lida"] else ft.Colors.BLUE_50,
                on_click=lambda e, n=notif: marcar_como_lida(page, n["id"]) or mostrar_tela_notificacoes(page, usuario)
            )
            for notif in notificacoes
        ], scroll="adaptive")
    else:
        lista_notificacoes = ft.Container(
            ft.Column([
                ft.Icon(ft.Icons.NOTIFICATIONS_NONE, size=48, color=ft.Colors.GREY),
                ft.Text("Nenhuma notificação", size=16, color=ft.Colors.GREY),
                ft.Text("Você não tem notificações no momento", size=14, color=ft.Colors.GREY_600),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=40,
            alignment=ft.alignment.center
        )
    
    page.clean()
    page.add(
        ft.Column([
            ft.Container(
                ft.Row([
                    ft.IconButton(ft.Icons.ARROW_BACK, on_click=voltar),
                    ft.Text("Notificações", size=20, weight="bold", expand=True),
                    ft.PopupMenuButton(
                        items=[
                            ft.PopupMenuItem(text="Marcar todas como lidas", on_click=marcar_todas_lidas),
                            ft.PopupMenuItem(text="Limpar todas", on_click=limpar_todas),
                        ]
                    )
                ]),
                padding=15,
                bgcolor=ft.Colors.BLUE,
                color=ft.Colors.WHITE
            ),
            lista_notificacoes
        ])
    )