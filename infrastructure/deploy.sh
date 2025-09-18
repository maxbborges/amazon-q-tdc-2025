#!/bin/bash
echo "🚀 Deploy da Arquitetura AWS Escalável - Controle de Finanças"
echo "============================================================="

# Verificar pré-requisitos
echo "🔍 Verificando pré-requisitos..."

# AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI não encontrado. Instale: https://aws.amazon.com/cli/"
    exit 1
fi

# CDK CLI
if ! command -v cdk &> /dev/null; then
    echo "❌ AWS CDK não encontrado. Instale: npm install -g aws-cdk"
    exit 1
fi

# Verificar credenciais AWS
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ Credenciais AWS não configuradas. Execute: aws configure"
    exit 1
fi

echo "✅ Pré-requisitos verificados"

# Instalar dependências Python
echo ""
echo "📦 Instalando dependências CDK..."
pip3 install -r requirements.txt

# Bootstrap CDK (se necessário)
echo ""
echo "🔧 Verificando bootstrap CDK..."
if ! aws cloudformation describe-stacks --stack-name CDKToolkit &> /dev/null; then
    echo "🔧 Fazendo bootstrap CDK..."
    cdk bootstrap
else
    echo "✅ CDK já está bootstrapped"
fi

# Validar template
echo ""
echo "🔍 Validando template CloudFormation..."
cdk synth scalable-architecture.py > /dev/null

if [ $? -eq 0 ]; then
    echo "✅ Template válido"
else
    echo "❌ Erro na validação do template"
    exit 1
fi

# Mostrar diferenças (se stack já existe)
echo ""
echo "📋 Verificando mudanças..."
cdk diff scalable-architecture.py

# Confirmar deploy
echo ""
read -p "🚀 Continuar com o deploy? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Deploy cancelado"
    exit 1
fi

# Deploy da stack
echo ""
echo "🚀 Iniciando deploy da arquitetura escalável..."
echo "⏱️  Tempo estimado: 15-20 minutos"
echo ""

cdk deploy scalable-architecture.py \
    --require-approval never \
    --progress events \
    --outputs-file outputs.json

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Deploy concluído com sucesso!"
    echo ""
    echo "📊 Outputs da Stack:"
    echo "==================="
    
    if [ -f "outputs.json" ]; then
        cat outputs.json | jq -r '.ScalableFinanceStack | to_entries[] | "\(.key): \(.value)"'
    fi
    
    echo ""
    echo "🔗 Próximos passos:"
    echo "1. Acesse o CloudFront URL para testar o frontend"
    echo "2. Teste os endpoints da API"
    echo "3. Configure alertas SNS (email/Slack)"
    echo "4. Configure domínio personalizado (opcional)"
    echo "5. Configure backup cross-region (opcional)"
    
    echo ""
    echo "📈 Monitoramento:"
    echo "- CloudWatch Dashboard: https://console.aws.amazon.com/cloudwatch/home#dashboards:name=Finance-App-Dashboard"
    echo "- X-Ray Traces: https://console.aws.amazon.com/xray/home#/traces"
    echo "- WAF Metrics: https://console.aws.amazon.com/wafv2/homev2/web-acls"
    
    echo ""
    echo "💰 Custos estimados:"
    echo "- Desenvolvimento: $15-25/mês"
    echo "- Produção (1K users): $75-150/mês"
    echo "- Produção (10K users): $500-1K/mês"
    
else
    echo ""
    echo "❌ Erro no deploy!"
    echo "🔍 Verifique os logs acima para detalhes"
    echo "🆘 Para rollback: cdk destroy scalable-architecture.py"
    exit 1
fi

echo ""
echo "🎉 Arquitetura escalável deployada com sucesso!"