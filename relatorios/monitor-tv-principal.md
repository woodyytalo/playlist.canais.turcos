# Monitor inteligente — TV principal

- Canais testados: **1**
- Respostas válidas: **0**
- Falhas: **1**
- Respostas lentas (≥5 s): **1**

## Análise da IA

IA externa aguardando o segredo OPENAI_API_KEY. Diagnóstico técnico local executado.

## Teste por canal

| Canal | Categoria | Estado | HTTP | Latência | Tipo | Detalhe |
|---|---|---|---:|---:|---|---|
| 1 - Euro Star TV (1) | Star TV | FALHA | - | 5139 ms | rede | The read operation timed out |

## Limites e segurança

O bot testa respostas HTTP/HLS e registra diagnósticos. Não altera links, não remove canais e não toca em TV 2, Euro ou Backup. HTTP 200 não garante reprodução contínua no aplicativo.
