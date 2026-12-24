# Registro de trabalho e dependências

Referência congelada em 6cd18e8. O trabalho foi dividido por arquivos. A leitura da base e a consulta de metadados ocorreram em paralelo. Os cálculos novos seguiram o congelamento dos respectivos protocolos. As atividades dos eixos 2 a 5 avançaram enquanto se buscava o suplemento de RHO. A ordem de prioridade científica permaneceu RHO, RUSH2A, RNA, metabolismo e recuperação.

Notas na ordem escopo, ambiguidade, dependências, profundidade e risco. Escala de 0 a 3. N0 0–2, N1 3–5, N2 6–9, N3 10–12 e N4 13–15. Risco 2 eleva a N3, risco 3 a N4. Ambiguidade 2 exige N2 e 3 exige investigação N3 ou superior. Sem dado indispensável, interrompe-se o teste dependente. Não se atribuem erros de acesso ao raciocínio. Não houve três falhas de aceite de uma tarefa.

| ID | Objetivo, entradas e dependência | Saída e arquivos sob responsabilidade | Aceite | Notas, total, nível |
|---|---|---|---|---|
| A | Auditar HEAD, documentos, tabelas e fontes. Sem dependência | AUDITORIA_BASE, REGISTRO_HIPOTESES, auditar_base.py, base.json e logs/base | SHA, duplicatas, verificadores e diferenças preservados | 3/2/2/3/2 = 12 N3 |
| B | Após A, rastrear ensaios, disponibilidade e escala de RHO | PROTOCOLOS/RHO, rho_fontes.csv e PENDENCIAS_ACESSO | Separar linhagens e travar desfecho antes das métricas | 3/3/2/3/2 = 13 N4 |
| C | Após B, comparar modelos no mapa de Manian e ensaios compatíveis | rho_dados, rho_validar, rho_figuras, test_rho, resultados/rho e RHO.md | Exclusão por posição e segmento, controle nulo, erros pareados e cobertura | 3/2/3/3/2 = 13 N4 |
| C2 | Após C, verificar efeito do ajuste repetido | RHO_EXPLORATORIO, rho_retreino e retreino_exploratorio.csv | Retreinar por posição sem separar suas cópias, identificar pós-hoc | 2/2/2/3/2 = 11 N3 |
| D | Após A, verificar JAEB, formular teste sem dados individuais | RUSH2A_ACESSO, protocolo, rush_contract e test_rush* | Minuta local, regra basal única, nenhum dado clínico e erros sintéticos rejeitados | 3/2/2/3/3 = 13 N4 |
| E | Após A, processar GEO e metadados de RPGR | RNA.md, protocolo, rna*, test_rna, resultados/rna | Confirmar sobreposição, unidade, expressão separada de composição e sensibilidade | 3/3/2/3/2 = 13 N4 |
| F | Após A, confrontar H01, M04 e M05 com medidas diretas | METABOLISMO, protocolo, metabolismo*, test_metabolismo e resultados/metabolismo | Balanço, identificabilidade e diagnóstico sintético separados de observações | 2/2/2/3/2 = 11 N3 |
| G | Após A, extrair H08–H10 das fontes primárias | RECUPERACAO, resultados/recuperacao e clinica_fontes | Classificar gargalos e negativos por mecanismo | 2/2/2/3/2 = 11 N3 |
| H | Após C, revisar cálculos e interpretação com D–G disponíveis | REVISAO, rho_auditar e logs | Reconstrução por sistema aumentado e contraste até 1e−8 | 3/2/3/3/3 = 14 N4 |
| I | Após H, repetir em cópia limpa, reunir entregáveis e verificar Git | Requisitos, manifests, relatórios, README e pacote | Testes no código congelado, hashes, limites, branch sem merge | 3/2/3/3/2 = 13 N4 |

Caminhos abreviados dentro de docs/fase4, scripts/fase4, tests/fase4, manifests/fase4 e resultados/fase4. A, B, C, C2 e I foram executados pela coordenação. Perfis recomendados disponíveis N3 gpt-6.1-sol high e N4 gpt-6-astra xhigh. A sessão principal não expõe confirmação de variante ou esforço, por isso não se atribui uma troca de modelo a ela. D e G compartilharam o especialista clínico N4. D, E e H usaram agentes configurados gpt-6-astra xhigh, F usou gpt-6.1-sol high. H iniciou após a conclusão de F. Máximo de três auxiliares simultâneos. Não foram usados serviços pagos adicionais nem estimativas de preço.
