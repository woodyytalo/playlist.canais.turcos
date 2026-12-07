# Monitor inteligente — TV principal

- Canais testados: **2**
- Respostas válidas: **2**
- Falhas: **0**
- Respostas lentas (≥5 s): **0**

## Análise da IA

IA externa aguardando o segredo OPENAI_API_KEY. Diagnóstico técnico local executado.

## Teste por canal

| Canal | Categoria | Estado | HTTP | Latência | Tipo | Detalhe |
|---|---|---|---:|---:|---|---|
| 1 - [939] 0904 - Kanal Plus (984) | Canais Internacionais | OK | 206 | 1415 ms | HLS | Resposta recebida |
| 2 - [1283] 1255 - RTG int (2832) | Canais Internacionais | OK | 200 | 872 ms | HTTP | Resposta recebida |

## Limites e segurança

O bot testa respostas HTTP/HLS e registra diagnósticos. Não altera links, não remove canais e não toca em TV 2, Euro ou Backup. HTTP 200 não garante reprodução contínua no aplicativo.
