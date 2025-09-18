# 🏗️ Infraestrutura AWS - Controle de Finanças

Esta pasta contém toda a infraestrutura como código (IaC) para deploy da aplicação na AWS.

## 📁 Estrutura

```
infrastructure/
├── app.py                  # Stack CDK principal
├── backend-lambda/         # Código Lambda para backend
│   └── lambda_handler.py   # Handler principal
├── frontend-aws/           # Frontend adaptado para AWS
│   └── index.html         # Aplicação web
├── deploy.sh              # Script de deploy
├── requirements.txt       # Dependências CDK
├── cdk.json              # Configuração CDK
└── README.md             # Este arquivo
```

## 🚀 Deploy na AWS

### Pré-requisitos
- AWS CLI configurado (`aws configure`)
- Python 3.9+
- Node.js 18+ (para CDK)

### Comandos

```bash
# Instalar AWS CDK
npm install -g aws-cdk

# Deploy completo
./deploy.sh

# Comandos individuais
cdk bootstrap          # Primeira vez
cdk synth             # Gerar template
cdk deploy            # Deploy
cdk destroy           # Remover recursos
```

## 🏗️ Arquitetura AWS

```mermaid
graph TB
    subgraph "AWS Cloud"
        subgraph "Frontend"
            S3[S3 Bucket] --> CF[CloudFront]
        end
        
        subgraph "Backend"
            API[API Gateway] --> Lambda[Lambda Function]
            Lambda --> DDB[DynamoDB]
        end
        
        CF --> API
    end
    
    User[Usuário] --> CF
    
    style S3 fill:#ff9900
    style API fill:#ff9900
    style Lambda fill:#ff9900
    style DDB fill:#ff9900
```

## 🔧 Recursos Criados

- **S3 Bucket**: Hospedagem do frontend
- **Lambda Function**: Backend serverless
- **API Gateway**: Endpoints REST
- **DynamoDB**: Base de dados NoSQL
- **IAM Roles**: Permissões necessárias

## 💰 Custos Estimados

- **S3**: ~$0.02/mês (1GB)
- **Lambda**: ~$0.20/mês (1M requests)
- **API Gateway**: ~$3.50/mês (1M requests)
- **DynamoDB**: ~$0.25/mês (25GB free tier)

**Total estimado**: ~$4/mês

## 🔒 Segurança

- CORS configurado
- IAM roles com princípio de menor privilégio
- HTTPS obrigatório
- Recursos com tags de identificação

## 📊 Monitorização

- CloudWatch Logs automático
- Métricas Lambda
- Alarmes DynamoDB
- X-Ray tracing (opcional)

## 🧹 Limpeza

```bash
cdk destroy
```

Remove todos os recursos criados (exceto logs do CloudWatch).