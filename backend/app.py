# Importações necessárias
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os
import logging

# Configuração da aplicação Flask
app = Flask(__name__)

# Configuração CORS para permitir requisições do frontend
CORS(app, origins=['http://localhost:7000', 'https://*.cloudfront.net'])

# Configuração de logging para debug
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Nome do arquivo da base de dados SQLite
DATABASE = 'finances.db'

def init_db():
    """
    Inicializa a base de dados SQLite.
    Cria a tabela 'expenses' se ela não existir.
    """
    try:
        conn = sqlite3.connect(DATABASE)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL CHECK(length(description) <= 200),
                amount REAL NOT NULL CHECK(amount > 0 AND amount <= 999999.99),
                category TEXT NOT NULL CHECK(category IN ('Alimentação', 'Transporte', 'Saúde', 'Entretenimento', 'Outros')),
                date TEXT NOT NULL CHECK(date LIKE '____-__-__'),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        logger.info("Base de dados inicializada com sucesso")
    except sqlite3.Error as e:
        logger.error(f"Erro ao inicializar base de dados: {e}")
    finally:
        if conn:
            conn.close()

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """
    Endpoint para obter todas as despesas.
    Retorna lista ordenada por data (mais recente primeiro).
    """
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.execute('SELECT id, description, amount, category, date FROM expenses ORDER BY date DESC, id DESC')
        expenses = [
            {
                'id': row[0], 
                'description': row[1], 
                'amount': float(row[2]), 
                'category': row[3], 
                'date': row[4]
            } 
            for row in cursor.fetchall()
        ]
        logger.info(f"Retornadas {len(expenses)} despesas")
        return jsonify(expenses)
    except sqlite3.Error as e:
        logger.error(f"Erro ao buscar despesas: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """
    Endpoint para adicionar nova despesa.
    Valida dados de entrada e adiciona à base de dados.
    """
    try:
        # Validação de dados de entrada
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Dados JSON inválidos'}), 400
        
        # Campos obrigatórios
        required_fields = ['description', 'amount', 'category', 'date']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Validações específicas
        if len(data['description']) > 200:
            return jsonify({'error': 'Descrição muito longa (máx. 200 caracteres)'}), 400
        
        try:
            amount = float(data['amount'])
            if amount <= 0 or amount > 999999.99:
                return jsonify({'error': 'Valor deve estar entre 0.01 e 999999.99'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Valor deve ser um número válido'}), 400
        
        valid_categories = ['Alimentação', 'Transporte', 'Saúde', 'Entretenimento', 'Outros']
        if data['category'] not in valid_categories:
            return jsonify({'error': 'Categoria inválida'}), 400
        
        # Validação básica de data (formato YYYY-MM-DD)
        import re
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', data['date']):
            return jsonify({'error': 'Data deve estar no formato YYYY-MM-DD'}), 400
        
        # Inserir na base de dados
        conn = sqlite3.connect(DATABASE)
        conn.execute(
            'INSERT INTO expenses (description, amount, category, date) VALUES (?, ?, ?, ?)',
            (data['description'], amount, data['category'], data['date'])
        )
        conn.commit()
        
        logger.info(f"Nova despesa adicionada: {data['description']} - €{amount}")
        return jsonify({'message': 'Despesa adicionada com sucesso'}), 201
        
    except sqlite3.Error as e:
        logger.error(f"Erro ao adicionar despesa: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """
    Endpoint para remover despesa por ID.
    Verifica se a despesa existe antes de remover.
    """
    try:
        conn = sqlite3.connect(DATABASE)
        
        # Verificar se a despesa existe
        cursor = conn.execute('SELECT id FROM expenses WHERE id = ?', (expense_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Despesa não encontrada'}), 404
        
        # Remover despesa
        conn.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
        conn.commit()
        
        logger.info(f"Despesa {expense_id} removida com sucesso")
        return jsonify({'message': 'Despesa removida com sucesso'})
        
    except sqlite3.Error as e:
        logger.error(f"Erro ao remover despesa: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/')
def home():
    """
    Endpoint de teste para verificar se o servidor está funcionando.
    """
    return '<h1>🚀 Backend Flask está funcionando!</h1><p>API de Controle de Finanças ativa na porta 5000</p>'

@app.route('/api/status')
def status():
    """
    Endpoint de status da API com informações básicas.
    """
    try:
        # Testar conexão com base de dados
        conn = sqlite3.connect(DATABASE)
        cursor = conn.execute('SELECT COUNT(*) FROM expenses')
        total_expenses = cursor.fetchone()[0]
        conn.close()
        
        return jsonify({
            'status': 'OK', 
            'message': 'API funcionando corretamente',
            'total_expenses': total_expenses,
            'endpoints': ['/api/expenses', '/api/status'],
            'version': '1.0.0'
        })
    except sqlite3.Error as e:
        logger.error(f"Erro no status: {e}")
        return jsonify({
            'status': 'ERROR',
            'message': 'Erro na base de dados'
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handler para endpoints não encontrados."""
    return jsonify({'error': 'Endpoint não encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handler para erros internos do servidor."""
    return jsonify({'error': 'Erro interno do servidor'}), 500

if __name__ == '__main__':
    # Inicializar base de dados
    init_db()
    
    # Configurar modo debug apenas em desenvolvimento
    debug_mode = os.environ.get('FLASK_ENV') == 'development'
    
    # Iniciar servidor Flask
    logger.info("Iniciando servidor Flask na porta 5000")
    app.run(debug=debug_mode, port=5000, host='0.0.0.0')