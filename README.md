# 🔌 Servidor MCP de chamados

Liga um assistente de IA, como o Claude, a um sistema de chamados de suporte. Você pergunta em português, e ele consulta os dados pelas ferramentas deste servidor.

> **Você:** Quais chamados de prioridade alta ainda não foram resolvidos?
>
> **Claude:** Há 3: #1 "Não consigo entrar no sistema", #5 "Erro 500 ao emitir nota" e #8 "E-mail de recuperação não chega".

MCP (Model Context Protocol) é um padrão aberto para conectar IA a programas e dados. Os dados deste projeto são fictícios.

## Ferramentas

| Ferramenta | O que faz | Altera dados? |
|---|---|---|
| `buscar_chamados` | Lista por texto, status ou prioridade | Não |
| `ver_chamado` | Mostra a descrição e os comentários | Não |
| `resumo` | Conta por status e os urgentes pendentes | Não |
| `comentar_chamado` | Acrescenta um comentário | Sim |

## Cuidados

- **A IA não recebe acesso ao banco.** Ela só usa essas quatro ferramentas, e nenhuma apaga ou muda o status.
- **Os valores são conferidos no servidor**, com consultas parametrizadas e limite de tamanho.
- **Texto de cliente é dado, não ordem.** O chamado 9 tenta mandar na IA de propósito, para demonstrar *prompt injection*. A instrução do servidor reduz o risco, e a falta de ferramentas perigosas limita o estrago.

## Como rodar

Precisa de Python 3.10 ou mais novo.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

No Claude Code, dentro desta pasta (Linux ou macOS):

```bash
claude mcp add chamados -- "$PWD/.venv/bin/python" "$PWD/servidor.py"
```

Depois pergunte: "faça um resumo dos chamados". O banco é criado na primeira vez. Para remover: `claude mcp remove chamados`.

## Testes

```bash
python -m pytest
```

Não chamam a IA nem precisam de internet. Um deles inicia o servidor de verdade e conversa com ele pelo protocolo.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `chamados.py` | Banco e regras, sem nada de MCP |
| `servidor.py` | Publica as funções como ferramentas MCP |

## Limitações

- Roda só no seu computador, sem login. Para uso em rede, precisaria de autenticação.
- A permissão para comentar é pedida pelo assistente, não pelo servidor.

Feito com apoio de IA na programação.
