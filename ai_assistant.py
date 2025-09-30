import flet as ft
import google.generativeai as genai
import os

def AIAssistantView(page: ft.Page):
    page.title = "Assistente de IA"

    # Configura a API do Gemini com a chave do ambiente
    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Chave de API do Google não encontrada no arquivo .env")
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
    except Exception as e:
        # Se a configuração falhar, mostra um erro e desabilita a interface
        return ft.View(
            "/ai_assistant",
            [ft.Text(f"Erro ao configurar a IA: {e}", color=ft.Colors.RED)],
            appbar=ft.AppBar(title=ft.Text("Assistente de IA"), bgcolor=ft.Colors.RED),
        )

    # Controles da interface
    pergunta_usuario = ft.TextField(
        label="Faça uma pergunta...",
        expand=True,
        on_submit=lambda e: enviar_pergunta_ai(e),
    )
    resposta_ai = ft.Markdown(
        "Olá! Como posso ajudar hoje?",
        selectable=True,
        extension_set="gitHubWeb",
        code_theme="atom-one-dark",
    )
    progresso = ft.ProgressRing(visible=False)

    def enviar_pergunta_ai(e):
        if not pergunta_usuario.value:
            return

        progresso.visible = True
        resposta_ai.value = ""
        page.update()

        try:
            response = model.generate_content(pergunta_usuario.value)
            resposta_ai.value = response.text
        except Exception as ex:
            resposta_ai.value = f"Ocorreu um erro ao processar sua pergunta: {ex}"
        
        progresso.visible = False
        pergunta_usuario.value = ""
        page.update()

    return ft.View(
        "/ai_assistant",
        controls=[
            ft.Column(
                [
                    ft.Text("Assistente de IA", size=30, weight=ft.FontWeight.BOLD),
                    ft.Row([
                        ft.ElevatedButton("Voltar", on_click=lambda e: page.go("/"), icon=ft.Icons.ARROW_BACK),
                    ]),
                    ft.Divider(),
                    ft.Container(
                        content=resposta_ai,
                        expand=True,
                        padding=10,
                        border=ft.border.all(1, ft.Colors.OUTLINE),
                        border_radius=ft.border_radius.all(5)
                    ),
                    ft.Row([progresso], alignment=ft.MainAxisAlignment.CENTER),
                    ft.Row([
                        pergunta_usuario,
                        ft.IconButton(icon=ft.Icons.SEND, on_click=enviar_pergunta_ai, tooltip="Enviar")
                    ])
                ],
                expand=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20
            )
        ],
        padding=20,
        scroll=ft.ScrollMode.ADAPTIVE,
    )