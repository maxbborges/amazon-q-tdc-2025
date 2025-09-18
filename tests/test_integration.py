import unittest
import requests
import time
import subprocess
import os
import signal

class TestIntegration(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        """Iniciar servidor Flask para testes de integração"""
        cls.backend_process = subprocess.Popen(
            ['python3', 'app.py'],
            cwd=os.path.join(os.path.dirname(__file__), '..', 'backend'),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(2)  # Aguardar servidor iniciar
        cls.base_url = 'http://localhost:5000'
    
    @classmethod
    def tearDownClass(cls):
        """Parar servidor Flask"""
        cls.backend_process.terminate()
        cls.backend_process.wait()
    
    def test_server_running(self):
        """Testar se servidor está rodando"""
        response = requests.get(f'{self.base_url}/')
        self.assertEqual(response.status_code, 200)
    
    def test_api_status(self):
        """Testar endpoint de status via HTTP"""
        response = requests.get(f'{self.base_url}/api/status')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'OK')
    
    def test_full_expense_workflow(self):
        """Testar fluxo completo: adicionar, listar, remover"""
        # 1. Listar despesas (deve estar vazio)
        response = requests.get(f'{self.base_url}/api/expenses')
        self.assertEqual(response.status_code, 200)
        initial_count = len(response.json())
        
        # 2. Adicionar despesa
        expense_data = {
            'description': 'Teste Integração',
            'amount': 25.75,
            'category': 'Transporte',
            'date': '2025-01-15'
        }
        response = requests.post(f'{self.base_url}/api/expenses', json=expense_data)
        self.assertEqual(response.status_code, 201)
        
        # 3. Verificar se foi adicionada
        response = requests.get(f'{self.base_url}/api/expenses')
        expenses = response.json()
        self.assertEqual(len(expenses), initial_count + 1)
        
        # Encontrar a despesa adicionada
        added_expense = next(e for e in expenses if e['description'] == 'Teste Integração')
        self.assertEqual(added_expense['amount'], 25.75)
        self.assertEqual(added_expense['category'], 'Transporte')
        
        # 4. Remover despesa
        expense_id = added_expense['id']
        response = requests.delete(f'{self.base_url}/api/expenses/{expense_id}')
        self.assertEqual(response.status_code, 200)
        
        # 5. Verificar se foi removida
        response = requests.get(f'{self.base_url}/api/expenses')
        expenses = response.json()
        self.assertEqual(len(expenses), initial_count)

if __name__ == '__main__':
    unittest.main()