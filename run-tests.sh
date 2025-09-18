#!/bin/bash
echo "🧪 Executando Testes da Aplicação de Finanças"
echo "=============================================="

cd tests

echo ""
echo "📋 Executando Testes de Unidade..."
python3 -m unittest test_backend.py -v

echo ""
echo "🔗 Executando Testes de Integração..."
python3 -m unittest test_integration.py -v

echo ""
echo "✅ Testes concluídos!"