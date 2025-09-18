#!/bin/bash
echo "🚀 Iniciando aplicação completa (Frontend + Backend)..."

# Iniciar backend em background
echo "Iniciando backend Flask..."
cd backend && python3 app.py &
BACKEND_PID=$!

# Aguardar backend iniciar
sleep 3

# Iniciar frontend em background
echo "Iniciando frontend..."
echo "Diretório atual: $(pwd)"
cd frontend/src && python3 -m http.server 7000 &
FRONTEND_PID=$!

# Aguardar frontend iniciar
sleep 2

echo "✅ Backend rodando na porta 5000"
echo "✅ Frontend rodando na porta 7000"
echo "🌐 Acesse: http://localhost:7000"
echo ""
echo "Para parar: kill $BACKEND_PID $FRONTEND_PID"

# Manter script rodando
wait