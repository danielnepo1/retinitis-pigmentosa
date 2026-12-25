# RUSH2A: auditoria de acesso e plano de aquisição

**BLOQUEADO POR ACESSO.** Nenhum dataset individual foi recebido, nenhum formulário preenchido/assinado, nenhum acordo aceito e nenhuma mensagem enviada. A página chama o conjunto de público, mas acesso depende de solicitação e acordos. Não é licença aberta. Eixo 2 N4 (3/2/2/3/3); auditoria documental e preparação não elevam evidência clínica.

Leitura local integral: README.md; hipoteses/README.md e perguntas.tsv; regeneracao-celular/README.md; docs/analise.md, mecanismos.md, metodo.md, resumo.html. Não havia AGENTS.md. Históricos preservados. Já havia distinção entre estrutura, função e cura e indicação de análise individual pendente. Nada aqui reinterpreta simulações como dados clínicos.

URLs exatas dos artigos, metadados, licenças e hashes estão no [catálogo de fontes](../../manifests/fase4/clinica_fontes.csv).

## Fontes oficiais e regras verificadas

- [Página JAEB](https://public.jaeb.org/ffb/view/RUSH2A): manda completar formulário RUSH2A 48M e enviar To RCC@jaeb.org, Cc FFB@jaeb.org; nenhum link de dataset bruto foi disponibilizado na página lida.
- [Formulário](https://s3.amazonaws.com/publicfiles.jaeb.org/FFBRUSH2448MSecondaryResearchRequestForm.docx): baseline até 4 anos, mínimo necessário, finalidade e publicação, compartilhamento externo, capacidade de assinar, afiliação; atestação DTPA/GDPR/LGPD. Versão/data não declaradas no corpo extraído. Nenhuma caixa foi marcada.
- [Governança 7](https://s3.amazonaws.com/publicfiles.jaeb.org/GovDoc7.pdf): capa v7.0 de 11 de abril de 2022 e rodapé “11-5-25 — NEW LOGO”, registrar ambos sem presumir atualização científica. §5.1.3.2, pp. 20–21, requer solicitação, acordos de confidencialidade/transferência/processamento, GDPR e possíveis termos adicionais. Independência institucional não é explicitamente aceita nem proibida: confirmar se pesquisador independente pode contratar e obter determinação ética apropriada, ou se exige instituição/parceiro. Não afirmar elegibilidade.

Publicação: §5.1.3.2 exige disclaimer abaixo e explicitar que autores não representam o consórcio. Regras de revisão prévia de 30 dias em §5.1.3.3.4 tratam dados **antes** de liberação pública; não aplicar automaticamente ao pacote anunciado público. Pedir quais regras contratuais de revisão, reconhecimento, coautoria, publicação de agregados/código e redistribuição se aplicam. §4.1 trata manuscritos do consórcio e não demonstra que este projeto é colaboração aprovada.

Texto de atribuição conferido visualmente na p. 21 (pdftotext omitiu partes): “The source of the data is the Foundation Fighting Blindness Consortium, but the analyses, content and conclusions presented herein are solely the responsibility of the authors and may not reflect the views of the Foundation Fighting Blindness.” Não é afirmação de uso de dados nesta fase.

Ética: os artigos relatam aprovações/consentimentos do estudo original, que não equivalem à autorização deste projeto. Antes de receber dados, obter determinação ética institucional ou autoridade competente conforme jurisdição e uso secundário, base legal/processamento, signatário e condições do custodiante. Não autodeclarar dispensa, aprovação ou anonimização irreversível. Nenhum arquivo individual irá para Git; esclarecer local de armazenamento, equipe mínima, retenção/eliminação, incidentes e proibição de reidentificação/redistribuição.

## Inventário real anunciado, não recebido

| Domínio | Disponibilidade no formulário | Escopo solicitado |
|---|---|---|
| Demografia, história/audiologia, audiograma, medicações, eventos, PRO, genética | Listados; genética pode exigir processamento | Somente elegibilidade/coorte e flags essenciais, sem variantes individuais completas ou audiologia |
| Exame, acuidade/refração, IOP | OU | Indicador olho de estudo; elegibilidade e flags de catarata/cirurgia, sem exames extras |
| FST e ERG | SE | Não solicitar |
| OCT volume | SE; Spectralis, 121 B-scans e raster de 7 linhas; cistos/SRF/VMT/ERM, espessura central, área EZ | EZ basal/48 meses, graduabilidade e flags essenciais; sem imagens inicialmente |
| Microperimetria | SE; MAIA, 89 locais; média, fixação/BCEA e pontos | Não solicitar nem substituir SP |
| Perimetria estática | SE; Octopus 900 Pro, GATE, estímulo de tamanho V “185pt grid”; 186 limiares, HOV total/30°, média | Três repetições basais, limiares/local, qualidade, grid/adjacência, média global |
| Perimetria cinética | OU; V4e/III4e/I4e e escotomas | Somente elegibilidade basal, não pontos/seguimento |

Visitas dependem da coorte (BL, BL+4 anos, anual); alguns valores do reading center não estão imediatamente prontos. A coleta de OCT em ambos olhos mencionada no PMID 40324556 não amplia a oferta SE do formulário. Confirmar release. A diferença 185/186 tem explicação nos artigos: grid historicamente chamado de 185 pontos e centro duplicado; dicionário/mapa continuam necessários. Arquivos clínicos, dicionário, dados faltantes, grid oficial e autorização **não disponíveis**. O projeto contém índices/agregados públicos; busca por nomes RUSH e formatos clínicos não encontrou conjunto longitudinal individual legítimo. Não inventar n final.

## Prioridade, contagens e sobreposição

O PMID 42986169 já descreve overlay SP–OCT, com três testes SP basais e avaliações anuais por quatro anos, usando faixas definidas pela EZ. Foram 96 olhos e 279 overlays basais, e 86 overlays graduáveis aos 48 meses. O PMID 40324556 descreve 105 participantes na coorte primária, 101 na análise OCT e 94 na análise MP. A área EZ média era 3,9 ± 5,3 mm² no início e 3,3 ± 4,1 mm² aos quatro anos, com taxa de −0,18 mm²/ano; 46% alcançaram o critério de perda de pelo menos 7 dB nos pontos de transição da MP.

O PMID 40157442 incluiu 103 olhos com SP em pelo menos dois momentos e 80 com KP pareada. A proporção que atingiu o limiar de progressão foi 45% nos pontos de transição da SP e 5% considerando todos os pontos; isso não representa ganho terapêutico. O PMID 39382872 descreve 105 participantes primários, 103 com pelo menos duas visitas e 95/103 que completaram a visita de quatro anos. O corte de área EZ basal >3 mm² reduz o efeito de piso na coorte preservada. Não trocar MP por SP ou áreas por larguras. Conferir contagens com a versão liberada, registrando diferenças antes de análise. [Protocolo congelado](PROTOCOLOS/RUSH2A.md).

## Rascunho local em inglês — NÃO ENVIADO

To: RCC@jaeb.org<br>
Cc: FFB@jaeb.org<br>
Subject: Eligibility and minimum-data inquiry — RUSH2A 48-month secondary research

Dear RUSH2A Coordinating Center,

This is a draft for a prospective requestor to review and complete. No data access or institutional authorization is being asserted. Could an independent researcher without an institutional affiliation apply for the RUSH2A public baseline-through-4-year dataset? Please clarify any institutional partner, qualified investigator, contracting signatory, ethics determination, data security, territorial processing and DTPA requirements, including applicable GDPR and LGPD obligations.

The proposed secondary analysis would evaluate whether a single baseline static-perimetry functional-transition summary improves prediction of study-eye ellipsoid-zone area at the nominal 48-month visit beyond baseline EZ area and static-perimetry mean sensitivity, and beyond persistence of baseline EZ area. Transition loci would be defined using only baseline sensitivity and the official outward adjacency map, with the published 8-dB baseline and 7-dB adjacent-drop thresholds. A frozen local protocol specifies study-eye selection, quality rules, baseline-repeat aggregation and ties. It acknowledges published RUSH2A FTP and SP–OCT overlay analyses and makes no novelty claim.

The proposed parsimonious linear models would use identical five-fold participant partitions, with no sharing of a person's eyes or visits across training and testing. Outcomes would include out-of-fold MAE, calibration and paired participant bootstrap intervals, with explicit missing-follow-up, censoring, floor/ceiling and range-restriction reporting. This is an exploratory prediction analysis, not a treatment-effect analysis or clinical validation.

Please advise availability of the following minimum fields: pseudonymous participant ID; original study-eye and primary-cohort indicators; eligibility flags; baseline/48-month visit labels and elapsed times; graded EZ area in mm² and gradability at baseline and 48 months; all three baseline SP repeat identifiers and point thresholds; official point coordinates, peripheral adjacency and duplicate-center convention; instrument/grid/version; reliability factor, false-positive rate, completion and reading-center quality flags; baseline SP mean sensitivity and its weighting convention; visit-missingness reasons; and minimal cataract/surgery, edema and imaging-quality flags. No direct identifiers, full genetic records, unrelated clinical histories or raw imaging are sought at this stage. Please confirm whether this restricted selection is feasible and supply the codebook, release date and data-handling rules before transfer.

Could you clarify publication/presentation notice or review requirements for this public release, the required acknowledgement/disclaimer, permitted aggregate outputs and code publication, and any restrictions on redistribution, retention and deletion? Please also confirm whether the study's original approvals cover this proposed secondary use or what separate ethics determination is required. No request form boxes or contractual attestations have yet been completed; no signature is provided in this draft.

Kind regards,<br>
[Prospective requestor — name, truthful affiliation/status and contact details to be completed by the person reviewing this draft]

## Execução e limites

Downloads públicos via curl --fail --max-time 30; extração PDF com pdftotext -layout, DOCX via zipfile/XML; revisão visual p. 21 via pdftoppm. PubMed get_articles/get_full_text_articles/get_copyright_status (serviço oficial, sem API paga/créditos). Fontes temporárias em /workspace/scratch/clinica; apenas síntese e metadados entram no repositório. Não reproduzir textos integrais protegidos. Testes: `python -m unittest discover -s tests/fase4 -p 'test_rush*.py' -v`; status: `python scripts/fase4/rush_contract.py`. Contrato não implementa ajuste de modelos nem acesso real. Sucesso sintético não libera o portão nem demonstra desempenho.
