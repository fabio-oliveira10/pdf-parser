# Parser de Extratos Internacionais BTG

Aplicação desenvolvida em Python para automatizar a leitura de extratos internacionais em PDF, extrair informações patrimoniais, consultar a PTAX oficial do Banco Central e gerar relatórios consolidados em Excel.

O projeto foi criado para reduzir atividades manuais de conferência e consolidação de dados, transformando informações presentes no extrato em uma estrutura organizada para análise e acompanhamento patrimonial.

---

## Visão Geral

A aplicação processa extratos internacionais do BTG Pactual, identifica os ativos presentes na carteira, captura indicadores patrimoniais relevantes e realiza a conversão automática dos valores de USD para BRL utilizando a cotação PTAX.

Ao final da execução, é gerado um arquivo Excel consolidado contendo as informações extraídas e os cálculos realizados.

---

## Escopo Atual

O projeto foi desenvolvido considerando a estrutura dos extratos internacionais atualmente utilizados pelo BTG Pactual.

As regras de leitura e validação foram construídas especificamente para esse layout.

Outros modelos de extrato podem exigir adaptações na lógica de extração.

---

## Funcionalidades

### Leitura de Extratos

- Leitura automática de arquivos PDF
- Identificação de ativos financeiros
- Extração de quantidades e preços
- Captura de informações patrimoniais do extrato

### Conversão Cambial

- Consulta automática da PTAX via API do Banco Central
- Conversão automática de USD para BRL
- Tratamento de falhas na obtenção da cotação

### Consolidação

- Organização dos ativos em estrutura tabular
- Cálculo dos valores convertidos para reais
- Exportação automática para Excel

### Interface

- Seleção do arquivo por interface gráfica
- Mensagens de sucesso, alerta e erro
- Utilização simples para usuários não técnicos

---

## Fluxo da Aplicação

```text
Extrato PDF
     │
     ▼
Leitura do Documento
     │
     ▼
Extração dos Ativos
     │
     ▼
Consulta PTAX
     │
     ▼
Conversão USD → BRL
     │
     ▼
Consolidação dos Dados
     │
     ▼
Geração do Excel
```

---

## Tecnologias Utilizadas

| Tecnologia | Aplicação |
|------------|------------|
| Python | Desenvolvimento da solução |
| Pandas | Manipulação e consolidação dos dados |
| PDFPlumber | Extração de conteúdo dos PDFs |
| Requests | Consulta à API do Banco Central |
| Tkinter | Interface gráfica |
| XlsxWriter | Geração do arquivo Excel |

---

## Estrutura das Informações Geradas

O relatório consolidado apresenta informações como:

- Código do ativo
- Quantidade
- Preço médio em USD
- Preço atual em USD
- Valor total em USD
- PTAX utilizada
- Valor convertido para BRL

Além disso, também são extraídos indicadores patrimoniais presentes no extrato:

- Beginning Account Value
- Deposits
- Dividend & Interest
- Withdrawals
- Other Activity
- Net Change in Portfolio Value
- Ending Account Value

---

## Regras de Validação

Durante a extração dos dados, algumas validações são realizadas para reduzir inconsistências:

- Conferência entre quantidade, preço atual e valor total informado
- Exclusão de registros não desejados
- Tratamento específico para posições de Money Market
- Tratamento de falhas na consulta da PTAX
- Verificação da consistência dos dados extraídos

---

## Desafios Resolvidos

- Extração de informações financeiras a partir de PDFs sem estrutura tabular padronizada
- Identificação automática de ativos dentro do extrato
- Conversão cambial utilizando dados oficiais do Banco Central
- Aplicação de regras de validação para aumentar a confiabilidade dos dados
- Consolidação automática das informações em Excel

---

## Como Executar

### Instalação

```bash
pip install pandas pdfplumber requests xlsxwriter
```

### Execução

```bash
python extrator.py
```

Após selecionar o extrato PDF, o sistema gera automaticamente um arquivo Excel consolidado na mesma pasta do documento original.

---

## Possíveis Evoluções

- [ ] Suporte para outros layouts de extrato
- [ ] Exportação para Google Sheets
- [ ] Histórico de PTAX por competência
- [ ] Registro de logs de processamento
- [ ] Dashboard de acompanhamento patrimonial

---

## Autor

**Fábio Oliveira**

Estudante de Ciências Contábeis – FIPECAFI

Python • Dados • Compliance • Automação
