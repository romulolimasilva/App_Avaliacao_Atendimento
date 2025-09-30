import flet as ft
import sqlite3


def get_db_connection():
    conn = sqlite3.connect('bancodedados.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_usuarios_table():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def insert_usuario(nome, email, senha):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)', (nome, email, senha))
    conn.commit()
    conn.close()


# aqui vai o login
def login(email, senha):
    email = email.lower() # o email fica minusculos para evitar problemas
    # NOTA: Em produção, nunca armazene senhas em texto plano. Use hashes.
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM usuarios WHERE email = ? AND senha = ?', (email, senha))
    usuario = cursor.fetchone()
    conn.close()
    if usuario:
        # Retorna sucesso e os dados do usuário como um dicionário
        return True, dict(usuario)
    else:
        # Retorna falha e uma mensagem de erro
        return False, "Email ou senha inválidos."


# Criar tabela para coleta de avaliações (escala 1 a 10)
def create_coletas_avaliacao_table():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS coletas_avaliacao (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,                -- opcional: referencia quem avaliou
            nota INTEGER NOT NULL CHECK(nota BETWEEN 1 AND 10),
            comentario TEXT,                   -- opcional: comentário livre
            data_avaliacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
        )
    ''')
    conn.commit()
    conn.close()

# Função para salvar as avaliações
def salvar_avaliacao(usuario_id, nota, comentario):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO coletas_avaliacao (usuario_id, nota, comentario) VALUES (?, ?, ?)', (usuario_id, nota, comentario))
    conn.commit()
    conn.close()
    return True
  
    

# Realizar uma consulta para obter as avaliações
def obter_avaliacoes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM coletas_avaliacao')
    avaliacoes = cursor.fetchall()
    conn.close()
    return avaliacoes
       
# Realizar uma consulta para obter as avaliações com o nome do usuário
def obter_avaliacoes_com_nomes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            ca.id, 
            u.nome, 
            ca.nota,
            ca.comentario,
            strftime('%d/%m/%Y %H:%M', ca.data_avaliacao, 'localtime') as data_formatada
        FROM 
            coletas_avaliacao ca
        JOIN 
            usuarios u ON ca.usuario_id = u.id
        ORDER BY ca.id DESC
    ''')
    avaliacoes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return avaliacoes

def obter_avaliacoes_por_usuario(usuario_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            ca.id, 
            u.nome, 
            ca.nota,
            ca.comentario,
            strftime('%d/%m/%Y %H:%M', ca.data_avaliacao, 'localtime') as data_formatada
        FROM 
            coletas_avaliacao ca
        JOIN 
            usuarios u ON ca.usuario_id = u.id
        WHERE
            ca.usuario_id = ?
        ORDER BY ca.id DESC
    ''', (usuario_id,))
    avaliacoes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return avaliacoes

def obter_contagem_notas():
    """Retorna a contagem de avaliações para cada nota."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT nota, COUNT(id) as total
        FROM coletas_avaliacao
        GROUP BY nota
    ''')
    contagem = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return contagem

def init_database():
    create_usuarios_table()
    create_coletas_avaliacao_table()
       
if __name__ == '__main__':
    create_usuarios_table()
    create_coletas_avaliacao_table()
    