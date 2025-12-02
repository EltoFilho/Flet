import flet as ft  # Importa a biblioteca Flet

# Função principal que representa a aplicação
def main(page: ft.Page):
    # Configurações básicas da janela
    page.title = "Sistema de Login"  # Define o título da janela
    page.window_width = 400           # Largura da janela
    page.window_height = 300          # Altura da janela
    page.window_resizable = False     # Impede que o usuário redimensione a janela
    page.vertical_alignment = ft.MainAxisAlignment.CENTER  # Centraliza verticalmente os elementos
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER  # Centraliza horizontalmente

    # Função chamada quando o botão de login é clicado
    def login_click(e):
        # Verifica se os campos foram preenchidos corretamente
        if username_field.value == "admin" and password_field.value == "1234":
            # Se estiver correto, mostra mensagem de sucesso
            message.value = "Login bem-sucedido! 🎉"
            message.color = "green"
        else:
            # Caso contrário, mostra erro
            message.value = "Usuário ou senha incorretos! ❌"
            message.color = "red"
        
        # Atualiza a mensagem na tela
        message.update()

    # Cria os campos de entrada
    username_field = ft.TextField(
        label="Usuário",        # Rótulo acima do campo
        width=300,              # Largura do campo
        text_align=ft.TextAlign.LEFT  # Alinhamento do texto digitado
    )

    password_field = ft.TextField(
        label="Senha",          # Rótulo
        password=True,          # Oculta o texto (mostra ●●●●)
        can_reveal_password=True,  # Permite mostrar/ocultar a senha com um ícone
        width=300,
        text_align=ft.TextAlign.LEFT
    )

    # Botão de login
    login_button = ft.ElevatedButton(
        text="Login",           # Texto do botão
        on_click=login_click,   # Função chamada ao clicar
        width=300
    )

    # Mensagem de feedback (sucesso/erro)
    message = ft.Text(value="", size=16)  # Texto inicial vazio

    # Adiciona todos os elementos à página
    page.add(
        ft.Column(  # Organiza os elementos em uma coluna vertical
            controls=[
                ft.Text("Bem-vindo!", size=24, weight=ft.FontWeight.BOLD),  # Título
                username_field,
                password_field,
                login_button,
                message
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20  # Espaço entre os elementos
        )
    )

# Executa o app
ft.app(target=main)