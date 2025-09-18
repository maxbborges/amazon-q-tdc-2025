import unittest
import json
import os
import sys
import tempfile

# Adicionar o diretório backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app import app, init_db

class TestFinanceAPI(unittest.TestCase):
    
    def setUp(self):
        """Configurar ambiente de teste"""
        self.db_fd, temp_db = tempfile.mkstemp()
        app.config['TESTING'] = True
        self.app = app.test_client()
        
        # Configurar DATABASE global
        import app as app_module
        self.original_db = app_module.DATABASE
        app_module.DATABASE = temp_db
        
        with app.app_context():
            init_db()
    
    def tearDown(self):
        """Limpar após teste"""
        import app as app_module
        os.close(self.db_fd)
        os.unlink(app_module.DATABASE)
        app_module.DATABASE = self.original_db
    
    def test_home_endpoint(self):
        """Testar endpoint home"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Backend Flask', response.data)
    
    def test_status_endpoint(self):
        """Testar endpoint de status"""
        response = self.app.get('/api/status')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'OK')
    
    def test_get_empty_expenses(self):
        """Testar busca de despesas vazias"""
        response = self.app.get('/api/expenses')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data, [])
    
    def test_add_expense(self):
        """Testar adição de despesa"""
        expense_data = {
            'description': 'Teste Almoço',
            'amount': 15.50,
            'category': 'Alimentação',
            'date': '2025-01-15'
        }
        response = self.app.post('/api/expenses', 
                                data=json.dumps(expense_data),
                                content_type='application/json')
        self.assertEqual(response.status_code, 201)
        
        # Verificar se foi adicionada
        response = self.app.get('/api/expenses')
        data = json.loads(response.data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['description'], 'Teste Almoço')
    
    def test_delete_expense(self):
        """Testar remoção de despesa"""
        # Adicionar despesa primeiro
        expense_data = {
            'description': 'Teste Delete',
            'amount': 10.00,
            'category': 'Outros',
            'date': '2025-01-15'
        }
        self.app.post('/api/expenses', 
                     data=json.dumps(expense_data),
                     content_type='application/json')
        
        # Buscar ID da despesa
        response = self.app.get('/api/expenses')
        data = json.loads(response.data)
        expense_id = data[0]['id']
        
        # Deletar despesa
        response = self.app.delete(f'/api/expenses/{expense_id}')
        self.assertEqual(response.status_code, 200)
        
        # Verificar se foi removida
        response = self.app.get('/api/expenses')
        data = json.loads(response.data)
        self.assertEqual(len(data), 0)

if __name__ == '__main__':
    unittest.main()