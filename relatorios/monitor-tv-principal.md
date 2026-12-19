# Monitor inteligente — TV principal

- Canais testados: **3**
- Respostas válidas: **3**
- Falhas: **0**
- Respostas lentas (≥5 s): **0**

## Análise da IA

IA externa aguardando o segredo OPENAI_API_KEY. Diagnóstico técnico local executado.

## Teste por canal

| Canal | Categoria | Estado | HTTP | Latência | Tipo | Detalhe |
|---|---|---|---:|---:|---|---|
| 1 - Star TV (720p) (3677) | Entretenimento | OK | 200 | 1111 ms | HLS | Resposta recebida |
| 2 - Euro Star TV (1) | Entretenimento | OK | 200 | 1091 ms | HLS | Resposta recebida |
| 3 - 4U TV (187) | Entretenimento | OK | 206 | 548 ms | HLS | Resposta recebida |

## Limites e segurança

O bot testa respostas HTTP/HLS e registra diagnósticos. Não altera links, não remove canais e não toca em TV 2, Euro ou Backup. HTTP 200 não garante reprodução contínua no aplicativo.
