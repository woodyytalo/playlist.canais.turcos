# EPG da playlist turca

O guia é gerado automaticamente pelo projeto [iptv-org/epg](https://github.com/iptv-org/epg), usando as fontes turcas:

- digiturk.com.tr
- dsmart.com.tr
- tvplus.com.tr
- turksatkablo.com.tr

O workflow **Atualizar EPG Turquia** executa a coleta a cada 6 horas e também pode ser iniciado manualmente pela aba Actions do GitHub. A coleta solicita até 7 dias de programação.

## Endereços publicados

- XMLTV: [guide.xml](guide.xml)
- Relatório de cobertura: [cobertura.json](cobertura.json)

O relatório informa quantos IDs da playlist foram encontrados exatamente, quantos puderam receber um alias por correspondência inequívoca do ID-base e quais continuam sem correspondência.

**Importante:** a cobertura não é presumida como 100%. O script não cria IDs artificiais e só cria aliases quando há um único ID de origem compatível e com programas no XMLTV. Canais sem correspondência continuam sem EPG.
