
import flet as ft
import database as database
from dotenv import load_dotenv
from home.home import HomeView
from user.cadastro_usuario import CadastroUsuarioView
from user.login import LoginView
from coletaavaliacao.coletar_avaliacao import ColetarAvaliacaoView
from admin.admin_avaliacoes import AdminAvaliacoesView
from admin.paineldenotas import PainelNotasView
from ai_assistant import AIAssistantView


def main(page: ft.Page):
    # Carrega as variáveis de ambiente do arquivo .env
    load_dotenv()

    page.title = "Avaliação de Atendimento"
    page.theme_mode = "light"

    # Inicia o banco para criar as tabelas
    database.init_database()

    def navigate(route):
        page.views.clear()

        # Rotas protegidas: só podem ser acessadas por usuários logados
        protected_routes = ["/coletar_avaliacao", "/admin/avaliacoes", "/admin/painel_notas", "/ai_assistant"]
        is_logged_in = page.session.get("user_id") is not None

        if page.route in protected_routes and not is_logged_in:
            # Se tentar acessar rota protegida sem login, redireciona para /login
            page.go("/login")
            return # Interrompe a execução para o roteador processar o redirecionamento
        
        if page.route == "/":
            page.views.append(HomeView(page))
        elif page.route == "/cadastro_usuario":
            page.views.append(CadastroUsuarioView(page))
        elif page.route == "/login":
            page.views.append(LoginView(page))
        elif page.route == "/coletar_avaliacao" and is_logged_in:
            page.views.append(ColetarAvaliacaoView(page))
        elif page.route == "/admin/avaliacoes" and is_logged_in:
            page.views.append(AdminAvaliacoesView(page))
        elif page.route == "/admin/painel_notas" and is_logged_in:
            page.views.append(PainelNotasView(page))
        elif page.route == "/ai_assistant" and is_logged_in:
            page.views.append(AIAssistantView(page))
            
        page.update()

    page.on_route_change = navigate
    page.go('/')


ft.app(target=main, view=ft.WEB_BROWSER)
    

    
    