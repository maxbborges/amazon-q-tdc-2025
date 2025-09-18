# 💰 Estimativa de Custos AWS - Controle de Finanças

## 📊 Resumo Executivo

| Cenário | Custo Mensal | Custo Anual |
|---------|--------------|-------------|
| **Desenvolvimento** | $0.50 - $2.00 | $6 - $24 |
| **Produção Baixa** | $3.50 - $8.00 | $42 - $96 |
| **Produção Média** | $15.00 - $35.00 | $180 - $420 |
| **Produção Alta** | $50.00 - $150.00 | $600 - $1,800 |

## 🏗️ Serviços AWS Utilizados

### 1. **AWS Lambda** (Backend)
- **Função**: Processamento de API requests
- **Runtime**: Python 3.9
- **Memória**: 512 MB
- **Timeout**: 30 segundos

| Cenário | Requests/mês | Duração média | Custo/mês |
|---------|--------------|---------------|-----------|
| Desenvolvimento | 1,000 | 200ms | $0.00 |
| Produção Baixa | 10,000 | 200ms | $0.20 |
| Produção Média | 100,000 | 200ms | $2.00 |
| Produção Alta | 1,000,000 | 200ms | $20.00 |

### 2. **Amazon API Gateway** (REST API)
- **Tipo**: REST API
- **Endpoints**: 4 (GET, POST, DELETE, OPTIONS)
- **Cache**: Desabilitado

| Cenário | Requests/mês | Custo/mês |
|---------|--------------|-----------|
| Desenvolvimento | 1,000 | $0.00 |
| Produção Baixa | 10,000 | $0.04 |
| Produção Média | 100,000 | $0.35 |
| Produção Alta | 1,000,000 | $3.50 |

### 3. **Amazon DynamoDB** (Base de Dados)
- **Modo**: On-Demand
- **Tabela**: expenses
- **Backup**: Automático

| Cenário | Reads/mês | Writes/mês | Storage (GB) | Custo/mês |
|---------|-----------|------------|--------------|-----------|
| Desenvolvimento | 1,000 | 500 | 0.1 | $0.03 |
| Produção Baixa | 10,000 | 5,000 | 1 | $0.28 |
| Produção Média | 100,000 | 50,000 | 5 | $2.75 |
| Produção Alta | 1,000,000 | 500,000 | 20 | $27.50 |

### 4. **Amazon S3** (Frontend Hosting)
- **Bucket**: Website estático
- **Conteúdo**: HTML, CSS, JS
- **Tamanho**: ~5 MB

| Cenário | Requests/mês | Transfer (GB) | Storage (GB) | Custo/mês |
|---------|--------------|---------------|--------------|-----------|
| Desenvolvimento | 100 | 0.1 | 0.005 | $0.00 |
| Produção Baixa | 1,000 | 1 | 0.005 | $0.01 |
| Produção Média | 10,000 | 10 | 0.005 | $0.10 |
| Produção Alta | 100,000 | 100 | 0.005 | $1.00 |

### 5. **Amazon CloudWatch** (Monitorização)
- **Logs**: Lambda + API Gateway
- **Métricas**: Padrão
- **Alarmes**: 2-5 alarmes

| Cenário | Log Data (GB) | Métricas | Alarmes | Custo/mês |
|---------|---------------|----------|---------|-----------|
| Desenvolvimento | 0.1 | Padrão | 2 | $0.50 |
| Produção Baixa | 0.5 | Padrão | 3 | $2.50 |
| Produção Média | 2 | Custom | 5 | $10.00 |
| Produção Alta | 10 | Custom | 10 | $50.00 |

## 📈 Detalhamento por Cenário

### 🧪 **Desenvolvimento** ($0.50 - $2.00/mês)
- **Usuários**: 1-2 desenvolvedores
- **Requests**: ~1,000/mês
- **Dados**: Mínimos
- **Monitorização**: Básica
- **Free Tier**: Cobre maioria dos custos

### 🏢 **Produção Baixa** ($3.50 - $8.00/mês)
- **Usuários**: 10-50 usuários
- **Requests**: ~10,000/mês
- **Dados**: ~1,000 despesas
- **Monitorização**: Padrão
- **Ideal para**: Uso pessoal/familiar

### 🏬 **Produção Média** ($15.00 - $35.00/mês)
- **Usuários**: 100-500 usuários
- **Requests**: ~100,000/mês
- **Dados**: ~10,000 despesas
- **Monitorização**: Avançada
- **Ideal para**: Pequenas empresas

### 🏭 **Produção Alta** ($50.00 - $150.00/mês)
- **Usuários**: 1,000+ usuários
- **Requests**: ~1,000,000/mês
- **Dados**: ~100,000 despesas
- **Monitorização**: Completa
- **Ideal para**: Empresas médias

## 💡 Otimizações de Custo

### ✅ **Incluídas no Projeto**
- **Serverless**: Paga apenas pelo uso
- **DynamoDB On-Demand**: Sem provisionamento
- **S3 Website**: Hosting econômico
- **Free Tier**: Aproveitamento máximo

### 🔧 **Possíveis Melhorias**
- **CloudFront CDN**: +$1-5/mês (melhor performance)
- **Route 53**: +$0.50/mês (domínio personalizado)
- **WAF**: +$5-10/mês (segurança adicional)
- **Backup S3**: +$0.10/mês (backup frontend)

## 📊 Comparação com Alternativas

| Solução | Custo/mês | Escalabilidade | Manutenção |
|---------|-----------|----------------|------------|
| **AWS Serverless** | $3.50-$35 | Automática | Mínima |
| **EC2 + RDS** | $15-$100 | Manual | Alta |
| **Heroku** | $25-$250 | Limitada | Baixa |
| **DigitalOcean** | $10-$50 | Manual | Média |

## 🎯 Recomendações

### 🚀 **Para Começar**
- **Ambiente**: Desenvolvimento
- **Custo**: ~$1/mês
- **Benefícios**: Free Tier + Aprendizado

### 📈 **Para Crescer**
- **Ambiente**: Produção Baixa → Média
- **Custo**: $3.50 → $35/mês
- **Benefícios**: Escalabilidade automática

### 🏆 **Para Escalar**
- **Ambiente**: Produção Alta
- **Custo**: $50-150/mês
- **Benefícios**: Performance + Confiabilidade

## 🔍 Monitorização de Custos

### 📊 **AWS Cost Explorer**
- Análise detalhada por serviço
- Previsões de custo
- Alertas de orçamento

### 🚨 **Alertas Recomendados**
- **$5/mês**: Alerta desenvolvimento
- **$25/mês**: Alerta produção baixa
- **$100/mês**: Alerta produção média

### 📈 **Métricas Importantes**
- **Cost per Request**: $0.0001 - $0.001
- **Cost per User**: $0.10 - $1.00/mês
- **Cost per Transaction**: $0.001 - $0.01

---

*Estimativas baseadas em preços AWS de Janeiro 2025 na região us-east-1. Custos podem variar conforme uso real e região escolhida.*