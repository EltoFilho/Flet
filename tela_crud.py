# tela_crud.py - ATUALIZADA COM DASHBOARD
import flet as ft
from sistema_notificacoes import (
    adicionar_notificacao,
    criar_badge_notificacoes,
    mostrar_tela_notificacoes,
)
from database import db
from datetime import datetime, date


def obter_texto_frequencia(freq):
    """Função auxiliar para obter texto da frequência"""
    frequencias = {
        "unica": "⚠️ Atividade Única",
        "diaria": "🔄 Diária",
        "semanal": "📅 Semanal",
        "mensal": "🗓️ Mensal",
    }
    return frequencias.get(freq, "⚠️ Atividade Única")


def obter_status_tarefa(status):
    """Função auxiliar para obter texto do status"""
    status_map = {
        "pendente": "⏳ Pendente",
        "concluida": "✅ Concluída",
        "atrasada": "🔴 Atrasada",
    }
    return status_map.get(status, "⏳ Pendente")


def mostrar_crud(page: ft.Page, usuario):
    try:
        # Busca apenas usuários idosos para o dropdown
        usuarios_idosos = [u for u in page.usuarios if u["tipo"] == "idoso"]

        # Dropdown para selecionar o idoso
        nome_idoso = ft.Dropdown(
            label="Nome do idoso pelo qual é responsável",
            width=320,
            options=[ft.dropdown.Option(u["nome"], u["nome"]) for u in usuarios_idosos],
            hint_text="Selecione o idoso",
        )

        descricao = ft.TextField(
            label="Descrição da atividade que você gostaria que ele fizesse",
            multiline=True,
            max_lines=5,
            width=320,
        )

        # CAMPOS PARA AGENDAMENTO
        data_atividade = ft.TextField(
            label="Data da atividade (DD/MM/AAAA)",
            width=320,
            hint_text="Ex: 15/12/2024",
        )

        horario_atividade = ft.Dropdown(
            label="Horário da atividade",
            width=320,
            options=[
                ft.dropdown.Option("06:00", "06:00 - Manhã"),
                ft.dropdown.Option("07:00", "07:00 - Manhã"),
                ft.dropdown.Option("08:00", "08:00 - Manhã"),
                ft.dropdown.Option("09:00", "09:00 - Manhã"),
                ft.dropdown.Option("10:00", "10:00 - Manhã"),
                ft.dropdown.Option("11:00", "11:00 - Manhã"),
                ft.dropdown.Option("12:00", "12:00 - Almoço"),
                ft.dropdown.Option("13:00", "13:00 - Tarde"),
                ft.dropdown.Option("14:00", "14:00 - Tarde"),
                ft.dropdown.Option("15:00", "15:00 - Tarde"),
                ft.dropdown.Option("16:00", "16:00 - Tarde"),
                ft.dropdown.Option("17:00", "17:00 - Tarde"),
                ft.dropdown.Option("18:00", "18:00 - Noite"),
                ft.dropdown.Option("19:00", "19:00 - Noite"),
                ft.dropdown.Option("20:00", "20:00 - Noite"),
                ft.dropdown.Option("21:00", "21:00 - Noite"),
            ],
            hint_text="Selecione o horário",
        )

        # Frequência da atividade
        frequencia_atividade = ft.Dropdown(
            label="Frequência da atividade",
            width=320,
            options=[
                ft.dropdown.Option("unica", "⚠️ Atividade Única"),
                ft.dropdown.Option("diaria", "🔄 Diária"),
                ft.dropdown.Option("semanal", "📅 Semanal"),
                ft.dropdown.Option("mensal", "🗓️ Mensal"),
            ],
            value="unica",
        )

        erro = ft.Text("", color=ft.Colors.RED, size=14)

        # Variável para controlar se está editando
        editando_tarefa_id = None

        def validar_data(data_str):
            """Valida se a data está no formato correto"""
            try:
                dia, mes, ano = map(int, data_str.split("/"))
                data = date(ano, mes, dia)
                # Verifica se a data não é no passado
                if data < date.today():
                    return False, "Data não pode ser no passado"
                return True, data.strftime("%d/%m/%Y")
            except:
                return False, "Data inválida. Use DD/MM/AAAA"

        def cadastrar_tarefa(e):
            nonlocal editando_tarefa_id

            if (
                not nome_idoso.value
                or not descricao.value.strip()
                or not data_atividade.value.strip()
                or not horario_atividade.value
            ):
                erro.value = "Preencha todos os campos obrigatórios."
                page.update()
                return

            # Valida a data
            data_valida, mensagem_data = validar_data(data_atividade.value.strip())
            if not data_valida:
                erro.value = mensagem_data
                page.update()
                return

            # Encontra o email do idoso selecionado
            idoso_selecionado = next(
                (u for u in usuarios_idosos if u["nome"] == nome_idoso.value), None
            )

            if not idoso_selecionado:
                erro.value = "Idoso não encontrado."
                page.update()
                return

            # Formata o agendamento completo
            agendamento_completo = f"{mensagem_data} às {horario_atividade.value}"
            if frequencia_atividade.value != "unica":
                frequencias = {
                    "diaria": " (Todos os dias)",
                    "semanal": " (Toda semana)",
                    "mensal": " (Todo mês)",
                }
                agendamento_completo += frequencias.get(frequencia_atividade.value, "")

            # EDITANDO TAREFA EXISTENTE
            if editando_tarefa_id is not None:
                for tarefa in page.tarefas:
                    if tarefa["id"] == editando_tarefa_id:
                        # Atualiza os dados da tarefa
                        tarefa.update(
                            {
                                "nome_idoso": nome_idoso.value,
                                "descricao": descricao.value.strip(),
                                "data": mensagem_data,
                                "horario": horario_atividade.value,
                                "agendamento_completo": agendamento_completo,
                                "frequencia": frequencia_atividade.value,
                                "data_edicao": datetime.now().strftime(
                                    "%d/%m/%Y %H:%M"
                                ),
                            }
                        )

                        # Notifica o idoso sobre a edição
                        adicionar_notificacao(
                            page,
                            tipo="tarefa_nova",
                            mensagem=f"✏️ Atividade editada: {descricao.value.strip()} - {agendamento_completo}",
                            usuario_destino=idoso_selecionado["email"],
                            tarefa=tarefa,
                        )

                        page.snack_bar = ft.SnackBar(
                            ft.Text("✅ Atividade atualizada com sucesso!"),
                            open=True,
                            bgcolor=ft.Colors.GREEN,
                        )
                        break

                editando_tarefa_id = None
                botao_principal.text = "📅 AGENDAR ATIVIDADE"

            # CRIANDO NOVA TAREFA
            else:
                # Encontra o maior ID atual para criar um novo
                max_id = (
                    max([t.get("id", 0) for t in page.tarefas]) if page.tarefas else 0
                )

                nova_tarefa = {
                    "id": max_id + 1,
                    "nome_idoso": nome_idoso.value,
                    "descricao": descricao.value.strip(),
                    "data": mensagem_data,
                    "horario": horario_atividade.value,
                    "agendamento_completo": agendamento_completo,
                    "frequencia": frequencia_atividade.value,
                    "usuario": usuario["email"],
                    "data_criacao": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "status": "pendente",
                    "data_conclusao": None,
                }

                page.tarefas.append(nova_tarefa)

                # ADICIONA NOTIFICAÇÃO PARA O IDOSO
                mensagem_notificacao = f"📅 Nova atividade: {descricao.value.strip()}"
                if frequencia_atividade.value != "unica":
                    mensagem_notificacao += f" - {agendamento_completo}"
                else:
                    mensagem_notificacao += (
                        f" - {mensagem_data} às {horario_atividade.value}"
                    )

                adicionar_notificacao(
                    page,
                    tipo="tarefa_nova",
                    mensagem=mensagem_notificacao,
                    usuario_destino=idoso_selecionado["email"],
                    tarefa=nova_tarefa,
                )

                page.snack_bar = ft.SnackBar(
                    ft.Text("✅ Atividade agendada com sucesso!"),
                    open=True,
                    bgcolor=ft.Colors.GREEN,
                )

            page.update()

            # Limpa os campos
            nome_idoso.value = ""
            descricao.value = ""
            data_atividade.value = ""
            horario_atividade.value = ""
            frequencia_atividade.value = "unica"
            erro.value = ""
            page.update()

        def editar_tarefa(tarefa_id):
            """Preenche o formulário com os dados da tarefa para edição"""
            nonlocal editando_tarefa_id

            tarefa = next((t for t in page.tarefas if t["id"] == tarefa_id), None)
            if tarefa:
                editando_tarefa_id = tarefa_id

                # Preenche os campos com os dados da tarefa
                nome_idoso.value = tarefa["nome_idoso"]
                descricao.value = tarefa["descricao"]
                data_atividade.value = tarefa["data"]
                horario_atividade.value = tarefa["horario"]
                frequencia_atividade.value = tarefa["frequencia"]

                # Atualiza o texto do botão
                botao_principal.text = "💾 ATUALIZAR ATIVIDADE"

                # Scroll para o topo do formulário
                page.scroll_to(0)
                page.update()

        def excluir_tarefa(tarefa_id):
            """Exclui uma tarefa com confirmação"""
            tarefa = next((t for t in page.tarefas if t["id"] == tarefa_id), None)
            if tarefa:
                # DIÁLOGO DE CONFIRMAÇÃO
                def confirmar_exclusao(e):
                    # Tenta excluir do banco, se disponível
                    sucesso_db = True
                    try:
                        sucesso_db = db.excluir_tarefa(tarefa_id)
                    except Exception:
                        # Se o banco falhar, continuamos com exclusão local para não travar a UX
                        sucesso_db = False

                    # Remove localmente (mantém sincronização caso não haja conexão)
                    page.tarefas = [t for t in page.tarefas if t["id"] != tarefa_id]
                    page.dialog.open = False

                    if sucesso_db:
                        page.snack_bar = ft.SnackBar(
                            ft.Text("🗑️ Atividade excluída com sucesso!"),
                            open=True,
                            bgcolor=ft.Colors.ORANGE,
                        )
                    else:
                        page.snack_bar = ft.SnackBar(
                            ft.Text(
                                "⚠️ Atividade removida localmente. Não foi possível confirmar exclusão no banco."
                            ),
                            open=True,
                            bgcolor=ft.Colors.YELLOW_700,
                        )

                    # Recarrega a lista de tarefas do banco quando possível para garantir consistência
                    try:
                        page.tarefas = db.buscar_tarefas()
                    except Exception:
                        pass

                    page.update()
                    mostrar_crud(page, usuario)

                def cancelar_exclusao(e):
                    page.dialog.open = False
                    page.update()

                page.dialog = ft.AlertDialog(
                    title=ft.Text("Confirmar Exclusão"),
                    content=ft.Text(
                        f"Tem certeza que deseja excluir a atividade:\n\"{tarefa['descricao']}\"?\n\nEsta ação não pode ser desfeita."
                    ),
                    actions=[
                        ft.TextButton("Cancelar", on_click=cancelar_exclusao),
                        ft.TextButton(
                            "Excluir",
                            on_click=confirmar_exclusao,
                            style=ft.ButtonStyle(color=ft.Colors.RED),
                        ),
                    ],
                    actions_alignment=ft.MainAxisAlignment.END,
                )
                page.dialog.open = True
                page.update()

        def home(e):
            mostrar_crud(page, usuario)

        def abrir_dashboard(e):
            from dashboard_cuidador import mostrar_dashboard

            mostrar_dashboard(page, usuario)

        def abrir_notificacoes(e):
            mostrar_tela_notificacoes(page, usuario)

        def ferramentas(e):
            page.snack_bar = ft.SnackBar(ft.Text("Ferramentas: em breve!"), open=True)
            page.update()

        def voltar_ao_login(e):
            from tela_login import mostrar_login

            mostrar_login(e.page)

        def cancelar_edicao(e):
            """Cancela a edição e volta ao modo de cadastro"""
            nonlocal editando_tarefa_id
            editando_tarefa_id = None
            botao_principal.text = "📅 AGENDAR ATIVIDADE"

            # Limpa os campos
            nome_idoso.value = ""
            descricao.value = ""
            data_atividade.value = ""
            horario_atividade.value = ""
            frequencia_atividade.value = "unica"
            erro.value = ""
            page.update()

        # Lista de tarefas cadastradas pelo cuidador
        minhas_tarefas = [
            tarefa for tarefa in page.tarefas if tarefa["usuario"] == usuario["email"]
        ]

        # Ordena tarefas por data mais próxima
        minhas_tarefas.sort(key=lambda x: datetime.strptime(x["data"], "%d/%m/%Y"))

        lista_tarefas = ft.Column(
            [
                ft.Container(
                    ft.Column(
                        [
                            # LINHA 1: Nome do idoso e Status
                            ft.Row(
                                [
                                    ft.Text(
                                        f"👴 {tarefa['nome_idoso']}",
                                        size=14,
                                        weight="bold",
                                        expand=True,
                                    ),
                                    ft.Text(
                                        obter_status_tarefa(tarefa["status"]),
                                        size=12,
                                        color=(
                                            ft.Colors.GREEN
                                            if tarefa["status"] == "concluida"
                                            else ft.Colors.ORANGE
                                        ),
                                    ),
                                ]
                            ),
                            # LINHA 2: Descrição
                            ft.Text(f"📋 {tarefa['descricao']}", size=12),
                            # LINHA 3: Agendamento
                            ft.Text(
                                f"📅 {tarefa['agendamento_completo']}",
                                size=11,
                                color=ft.Colors.BLUE_700,
                            ),
                            # LINHA 4: Frequência e datas
                            ft.Row(
                                [
                                    ft.Text(
                                        f"🔄 {obter_texto_frequencia(tarefa['frequencia'])}",
                                        size=10,
                                        color=ft.Colors.GREY_700,
                                        expand=True,
                                    ),
                                    ft.Text(
                                        f"📝 {tarefa['data_criacao']}",
                                        size=9,
                                        color=ft.Colors.GREY_600,
                                    ),
                                ]
                            ),
                            # LINHA 5: Data de conclusão (se existir)
                            (
                                ft.Text(
                                    f"✅ Concluída em: {tarefa['data_conclusao']}",
                                    size=9,
                                    color=ft.Colors.GREEN,
                                )
                                if tarefa["status"] == "concluida"
                                and tarefa["data_conclusao"]
                                else ft.Container(height=0)
                            ),
                            # LINHA 6: Data de edição (se existir)
                            (
                                ft.Text(
                                    f"✏️ Editada em: {tarefa['data_edicao']}",
                                    size=9,
                                    color=ft.Colors.BLUE,
                                )
                                if tarefa.get("data_edicao")
                                else ft.Container(height=0)
                            ),
                            # LINHA 7: BOTÕES DE AÇÃO
                            ft.Row(
                                [
                                    # Botão Editar
                                    ft.ElevatedButton(
                                        "✏️ Editar",
                                        on_click=lambda e, t_id=tarefa[
                                            "id"
                                        ]: editar_tarefa(t_id),
                                        style=ft.ButtonStyle(
                                            color=ft.Colors.WHITE,
                                            bgcolor=ft.Colors.BLUE,
                                            padding=ft.padding.symmetric(
                                                horizontal=10, vertical=5
                                            ),
                                        ),
                                        height=35,
                                    ),
                                    # Botão Excluir
                                    ft.ElevatedButton(
                                        "🗑️ Excluir",
                                        on_click=lambda e, t_id=tarefa[
                                            "id"
                                        ]: excluir_tarefa(t_id),
                                        style=ft.ButtonStyle(
                                            color=ft.Colors.WHITE,
                                            bgcolor=ft.Colors.RED,
                                            padding=ft.padding.symmetric(
                                                horizontal=10, vertical=5
                                            ),
                                        ),
                                        height=35,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                            ),
                        ]
                    ),
                    padding=12,
                    margin=ft.margin.only(bottom=8),
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=8,
                    bgcolor=ft.Colors.WHITE,
                )
                for tarefa in minhas_tarefas
            ],
            scroll="adaptive",
        )

        # BOTÃO PRINCIPAL DINÂMICO (Agendar/Atualizar)
        botao_principal = ft.ElevatedButton(
            "📅 AGENDAR ATIVIDADE",
            width=320,
            on_click=cadastrar_tarefa,
            style=ft.ButtonStyle(color=ft.Colors.WHITE, bgcolor=ft.Colors.BLUE),
        )

        # BOTÃO CANCELAR EDICAO (só aparece quando editando)
        botao_cancelar = ft.OutlinedButton(
            "❌ Cancelar Edição",
            width=320,
            on_click=cancelar_edicao,
            style=ft.ButtonStyle(color=ft.Colors.RED),
        )

        # BOTÃO DE NOTIFICAÇÕES COM BADGE
        botao_notificacoes = criar_badge_notificacoes(page, usuario, abrir_notificacoes)

        bottom = ft.BottomAppBar(
            content=ft.Row(
                [
                    ft.IconButton(
                        ft.Icons.DASHBOARD, on_click=abrir_dashboard
                    ),  # ✅ NOVO BOTÃO DASHBOARD
                    ft.IconButton(ft.Icons.HOME, on_click=home),
                    botao_notificacoes,
                    ft.IconButton(ft.Icons.SETTINGS, on_click=ferramentas),
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            bgcolor=ft.Colors.WHITE,
        )

        page.clean()
        page.add(
            ft.Column(
                [
                    ft.Container(
                        ft.Text(
                            f"Bem-vindo, Cuidador {usuario.get('nome', 'Usuário')}! 👩‍⚕️",
                            size=20,
                            color=ft.Colors.WHITE,
                        ),
                        bgcolor=ft.Colors.BLUE,
                        padding=20,
                        alignment=ft.alignment.center,
                    ),
                    ft.Container(
                        ft.Text("Agendar Nova Atividade", size=18, weight="bold"),
                        margin=ft.margin.only(top=20, bottom=10),
                    ),
                    # CAMPOS DO FORMULÁRIO
                    nome_idoso,
                    descricao,
                    data_atividade,
                    horario_atividade,
                    frequencia_atividade,
                    erro,
                    # BOTÕES PRINCIPAIS
                    botao_principal,
                    (
                        botao_cancelar
                        if editando_tarefa_id is not None
                        else ft.Container(height=0)
                    ),
                    ft.Container(
                        ft.Text("Atividades Agendadas", size=16, weight="bold"),
                        margin=ft.margin.only(top=30, bottom=10),
                    ),
                    (
                        lista_tarefas
                        if minhas_tarefas
                        else ft.Container(
                            ft.Column(
                                [
                                    ft.Icon(
                                        ft.Icons.CALENDAR_TODAY,
                                        size=48,
                                        color=ft.Colors.GREY,
                                    ),
                                    ft.Text(
                                        "Nenhuma atividade agendada",
                                        size=14,
                                        color=ft.Colors.GREY,
                                    ),
                                    ft.Text(
                                        "Use o formulário acima para agendar atividades",
                                        size=12,
                                        color=ft.Colors.GREY_600,
                                    ),
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            padding=20,
                            alignment=ft.alignment.center,
                        )
                    ),
                    ft.TextButton("Sair", on_click=voltar_ao_login),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=15,
            )
        )
        page.bottom_app_bar = bottom
        page.update()

    except Exception as ex:
        page.clean()
        page.add(
            ft.Column(
                [
                    ft.Text(
                        "❌ Erro ao carregar atividades", color=ft.Colors.RED, size=20
                    ),
                    ft.Text(str(ex), size=14, selectable=True),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            )
        )
        page.update()
