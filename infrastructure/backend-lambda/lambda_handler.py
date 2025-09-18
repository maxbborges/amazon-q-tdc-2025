import json
import boto3
import uuid
from datetime import datetime
import os

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['EXPENSES_TABLE'])

def handler(event, context):
    """Handler principal da Lambda"""
    
    # Headers CORS
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, Authorization'
    }
    
    try:
        http_method = event['httpMethod']
        path = event['path']
        
        if http_method == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': ''
            }
        
        if path == '/api/expenses':
            if http_method == 'GET':
                return get_expenses(headers)
            elif http_method == 'POST':
                return add_expense(event, headers)
        
        elif path.startswith('/api/expenses/'):
            expense_id = path.split('/')[-1]
            if http_method == 'DELETE':
                return delete_expense(expense_id, headers)
        
        return {
            'statusCode': 404,
            'headers': headers,
            'body': json.dumps({'error': 'Endpoint não encontrado'})
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }

def get_expenses(headers):
    """Obter todas as despesas"""
    try:
        response = table.scan()
        expenses = response['Items']
        
        # Ordenar por data (mais recente primeiro)
        expenses.sort(key=lambda x: x.get('date', ''), reverse=True)
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(expenses)
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }

def add_expense(event, headers):
    """Adicionar nova despesa"""
    try:
        body = json.loads(event['body'])
        
        expense = {
            'id': str(uuid.uuid4()),
            'description': body['description'],
            'amount': float(body['amount']),
            'category': body['category'],
            'date': body['date'],
            'created_at': datetime.now().isoformat()
        }
        
        table.put_item(Item=expense)
        
        return {
            'statusCode': 201,
            'headers': headers,
            'body': json.dumps({'message': 'Despesa adicionada com sucesso'})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }

def delete_expense(expense_id, headers):
    """Remover despesa"""
    try:
        table.delete_item(Key={'id': expense_id})
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({'message': 'Despesa removida com sucesso'})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'error': str(e)})
        }