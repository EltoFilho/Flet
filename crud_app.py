import flet as ft

tasks = []

# ---------- TELA DE LOGIN ESTILIZADA ----------
def login_view(page: ft.Page):
    def login_click(e):
        if email_field.value == "admin@somazoi.com" and password_field.value == "1234":
            page.go("/")
        else:
            message.value = "Email ou senha incorretos!"
            message.color = "red"
            message.update()

    logo = ft.Icon(ft.Icons.PERSON_OUTLINE, size=80, color=ft.Colors.WHITE)

    email_field = ft.TextField(
        label="Email",
        hint_text="Coloque seu email aqui",
        width=300,
    )
    password_field = ft.TextField(
        label="Senha",
        hint_text="Coloque sua senha aqui",
        password=True,
        can_reveal_password=True,
        width=300,
    )
    message = ft.Text("", size=14, color="red")

    login_button = ft.ElevatedButton(
        text="ENTRAR",
        width=300,
        height=50,
        bgcolor=ft.Colors.BLUE_700,
        color=ft.Colors.WHITE,
        on_click=login_click,
    )

    return ft.View(
        route="/login",
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Container(logo, margin=ft.margin.only(top=30, bottom=20)),
                                    ft.Text("Iniciar sessão", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                    email_field,
                                    password_field,
                                    message,
                                    login_button,
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=15,
                            ),
                            bgcolor=ft.Colors.WHITE,
                            border_radius=ft.border_radius.only(top_left=20, top_right=20),
                            padding=20,
                            margin=ft.margin.only(top=80),
                        ),
                    ],
                ),
                bgcolor=ft.Colors.BLUE_700,
                expand=True,
            ),
        ],
    )

# ---------- TELA PRINCIPAL (CRUD) ----------
def main_view(page: ft.Page):
    task_input = ft.TextField(label="Nova tarefa", width=300)
    task_list = ft.Column(spacing=10)

    def update_tasks():
        task_list.controls.clear()
        for i, task in enumerate(tasks):
            task_list.controls.append(
                ft.Row(
                    [
                        ft.Text(task, size=16),
                        ft.IconButton(ft.Icons.EDIT, data=i, on_click=edit_task_handler),
                        ft.IconButton(ft.Icons.DELETE, data=i, on_click=delete_task_handler),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
            )
        if task_list.page:
            task_list.update()

    def add_task(e):
        if task_input.value.strip():
            tasks.append(task_input.value.strip())
            task_input.value = ""
            update_tasks()

    def edit_task_handler(e):
        index = e.control.data
        page = e.page
        new_input = ft.TextField(value=tasks[index], width=250)

        def save_edit(e):
            tasks[index] = new_input.value
            dlg.open = False
            update_tasks()
            page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Editar tarefa"),
            content=new_input,
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dlg, 'open', False)),
                ft.TextButton("Salvar", on_click=save_edit),
            ]
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    def delete_task_handler(e):
        index = e.control.data
        tasks.pop(index)
        update_tasks()

    def logout(e):
        page.go("/login")

    update_tasks()

    return ft.View(
        route="/",
        controls=[
            ft.AppBar(
                title=ft.Text("CRUD App"),
                bgcolor=ft.Colors.BLUE_700,
                actions=[ft.IconButton(ft.Icons.LOGOUT, on_click=logout)],
            ),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Minhas Tarefas", size=20, weight=ft.FontWeight.BOLD),
                        ft.Row([task_input, ft.ElevatedButton("Adicionar", on_click=add_task)]),
                        ft.Divider(),
                        task_list,
                    ],
                    spacing=15,
                ),
                padding=20,
            ),
        ],
    )

# ---------- FUNÇÃO PRINCIPAL ----------
def main(page: ft.Page):
    page.title = "Sistema com Login e CRUD"
    page.window.width = 400
    page.window.height = 600

    def route_change(route):
        page.views.clear()
        if page.route == "/login" or page.route == "":
            page.views.append(login_view(page))
        elif page.route == "/":
            page.views.append(main_view(page))
        page.update()

    page.on_route_change = route_change
    page.go("/login")

# Inicia o app no modo desktop
ft.app(target=main)