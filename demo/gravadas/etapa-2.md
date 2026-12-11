# Etapa 2: consolidação
Reunião: Painel de Ruptura de Estoque

## Critérios de aceite
| Requisito | Cenário | Fase |
|---|---|---|
| RF-01 | Cenário 1 — fluxo principal (estoque físico totalmente reservado para e-commerce) | Entrega |
| RF-01 | Cenário 2 — exceção de saldo disponível negativo por erro de baixa | Entrega |
| RF-01 | Cenário 3 — saldo disponível positivo após desconto de reserva | Entrega |
| RF-02 | Cenário 1 — fluxo principal (SKU ativo com venda recente na loja) | Entrega |
| RF-02 | Cenário 2 — exceção de SKU ativo sem venda na janela na loja | Entrega |
| RF-03 | Cenário 1 — fluxo principal (cálculo percentual da taxa de ruptura por par SKU e loja) | Entrega |
| RF-04 | Cenário 1 — fluxo principal (apuração com a foto das 08:00 após inventário noturno) | Entrega |
| RF-05 | Cenário 1 — fluxo principal (exclusão de SKU com status descontinuado) | Entrega |
| RF-06 | Cenário 1 — fluxo principal (exclusão de produto sazonal fora dos meses de venda) | Entrega |
| RF-06 | Cenário 2 — exceção de produto sazonal dentro dos meses de venda | Entrega |
| RF-07 | Cenário 1 — fluxo principal (manutenção de SKU em promoção no cálculo de ruptura) | Entrega |
| RF-08 | Cenário 1 — fluxo principal (tratamento de medicamentos controlados pendente de decisão) | Levantamento |
| RF-09 | Cenário 1 — fluxo principal (loja com entrega diária do CD contabiliza ruptura no 1º dia) | Entrega |
| RF-09 | Cenário 2 — exceção de loja com abastecimento semanal no 1º dia zerado (sem ruptura) | Entrega |
| RF-09 | Cenário 3 — exceção de loja com abastecimento semanal no 2º dia seguido zerado (com ruptura) | Entrega |
| RF-09 | Cenário 4 — exceção de loja com abastecimento semanal reposta antes do 2º dia | Entrega |
| RF-10 | Cenário 1 — fluxo principal (classificação nas faixas 80%, 15% e 5% por loja) | Entrega |
| RF-11 | Cenário 1 — fluxo principal (atribuição da categoria Sem categoria) | Entrega |
| RF-12 | Cenário 1 — fluxo principal (exibição segmentada, metas e filtros no painel) | Entrega |
| RF-13 | Cenário 1 — perfil Gerente de Loja | Entrega |
| RF-13 | Cenário 2 — perfil Gerente Regional | Entrega |
| RF-13 | Cenário 3 — perfis Supply Chain e Diretoria | Entrega |
| RF-14 | Cenário 1 — fluxo principal (disparo de e-mail para Curva A zerada) | Entrega |
| RF-14 | Cenário 2 — exceção de itens Curva B ou C zerados (não dispara alerta) | Entrega |
| RNF-01 | Cenário 1 — fluxo principal (disponibilidade das tabelas Bronze do ERP Nexus) | Levantamento |
| RNF-02 | Cenário 1 — fluxo principal (geração das tabelas detalhada e agregada na camada Gold) | Entrega |
| RNF-03 | Cenário 1 — fluxo principal (disponibilidade de série histórica de 12 meses) | Levantamento |
| RNF-04 | Cenário 1 — fluxo principal (retenção de 3 anos nas camadas Silver e Gold) | Entrega |
| RNF-05 | Cenário 1 — fluxo principal (encadeamento de horários entre Nexus, Data Lake e Interact) | Entrega |
| RNF-06 | Cenário 1 — fluxo principal (suporte à volumetria diária dentro do limite do conector) | Levantamento |

## Escopo
| Classificação | Assunto |
|---|---|
| Escopo previsto | Cálculo diário de ruptura nas 120 lojas no Data Lake e painel no Interact (Fase 1) |
| Fase 2 | Cálculo de venda perdida com ruptura (média de venda dos últimos 28 dias vezes os dias em ruptura) |
| Fora do escopo | Indicadores de ruptura no Centro de Distribuição (CD), ruptura no e-commerce e previsão de demanda |
| Já encaminhado/esclarecido | Permanência de produtos em promoção no cálculo e agrupamento de itens sem categoria cadastrada como 'Sem categoria' |
| Fora do roteiro | Problema operacional de produtos vencidos na prateleira na Regional Sul |
| Fora do roteiro | Autorização de gravação e transcrição da reunião e aviso de entrada posterior da área de BI |

## Cobertura do roteiro
Sem roteiro anexado.

## Possíveis requisitos não extraídos
- Nenhum.

## Dados para conferência (não editar)

```json
{
  "etapa": 2,
  "criterios_aceite": [
    {
      "requisito": "RF-01",
      "cenario": "Cenário 1 — fluxo principal (estoque físico totalmente reservado para e-commerce)",
      "fase": "Entrega",
      "dado": "um SKU elegível no mix da loja com 2 unidades no estoque físico e 2 unidades reservadas para retirada de e-commerce na foto das 08:00",
      "quando": "o cálculo diário de ruptura for executado na camada Gold",
      "entao": "o sistema calcula estoque disponível igual a 0 (físico menos reservado) e classifica o par SKU e loja como em ruptura (flag de ruptura verdadeira)",
      "ressalva": "Sujeito à localização técnica do campo de estoque reservado para e-commerce no Data Lake.",
      "evidencias": [
        {
          "id": "T-022",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-01",
      "cenario": "Cenário 2 — exceção de saldo disponível negativo por erro de baixa",
      "fase": "Entrega",
      "dado": "um SKU elegível no mix da loja com saldo de estoque disponível negativo na foto das 08:00",
      "quando": "o cálculo diário de ruptura for executado na camada Gold",
      "entao": "o sistema classifica o par SKU e loja como em ruptura (flag de ruptura verdadeira)",
      "ressalva": "Sujeito à localização técnica do campo de estoque reservado para e-commerce no Data Lake.",
      "evidencias": [
        {
          "id": "T-020",
          "horario": "00:00:00"
        }
      ]
    },
    {
      "requisito": "RF-01",
      "cenario": "Cenário 3 — saldo disponível positivo após desconto de reserva",
      "fase": "Entrega",
      "dado": "um SKU elegível no mix da loja com 2 unidades no estoque físico e 1 unidade reservada para retirada de e-commerce na foto das 08:00",
      "quando": "o cálculo diário de ruptura for executado na camada Gold",
      "entao": "o sistema calcula estoque disponível igual a 1 (maior que zero) e não classifica o par SKU e loja como em ruptura (flag de ruptura falsa)",
      "ressalva": "Sujeito à localização técnica do campo de estoque reservado para e-commerce no Data Lake.",
      "evidencias": [
        {
          "id": "T-022",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-02",
      "cenario": "Cenário 1 — fluxo principal (SKU ativo com venda recente na loja)",
      "fase": "Entrega",
      "dado": "um SKU com status ativo no cadastro e pelo menos uma venda registrada naquela loja dentro da janela vigente (60 dias conforme correção na Parte 2, ou 90 dias conforme retomado no resumo final)",
      "quando": "a elegibilidade ao mix da loja for avaliada no processamento diário",
      "entao": "o par SKU e loja é incluído no mix (flag de mix verdadeira) e compõe o denominador da taxa de ruptura",
      "ressalva": "Divergência não resolvida entre janela móvel de 60 dias (T-077, T-079) e 90 dias (T-024, T-112).",
      "evidencias": [
        {
          "id": "T-077",
          "horario": "00:22:24"
        },
        {
          "id": "T-079",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "requisito": "RF-02",
      "cenario": "Cenário 2 — exceção de SKU ativo sem venda na janela na loja",
      "fase": "Entrega",
      "dado": "um SKU com status ativo no cadastro mas sem nenhuma venda registrada naquela loja específica dentro da janela móvel vigente",
      "quando": "a elegibilidade ao mix da loja for avaliada no processamento diário",
      "entao": "o par SKU e loja é excluído do mix (flag de mix falsa) e não entra no cálculo da taxa de ruptura",
      "ressalva": "Divergência não resolvida entre janela móvel de 60 dias (T-077, T-079) e 90 dias (T-024, T-112).",
      "evidencias": [
        {
          "id": "T-024",
          "horario": "00:05:00"
        },
        {
          "id": "T-079",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "requisito": "RF-03",
      "cenario": "Cenário 1 — fluxo principal (cálculo percentual da taxa de ruptura por par SKU e loja)",
      "fase": "Entrega",
      "dado": "um conjunto de pares SKU e loja elegíveis no mix e um subconjunto desses pares classificados em ruptura",
      "quando": "a taxa de ruptura for consolidada para qualquer recorte (loja, regional, categoria ou curva ABC)",
      "entao": "o sistema calcula a taxa exatamente pela fórmula (quantidade de pares SKU e loja em ruptura / quantidade de pares SKU e loja no mix) * 100",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-026",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-04",
      "cenario": "Cenário 1 — fluxo principal (apuração com a foto das 08:00 após inventário noturno)",
      "fase": "Entrega",
      "dado": "o inventário noturno do ERP Nexus encerrado às 07:00 e a posição diária de estoque capturada às 08:00",
      "quando": "o pipeline diário processar o indicador de ruptura",
      "entao": "o cálculo utiliza exclusivamente a posição de estoque das 08:00, bloqueando qualquer extração antecipada às 06:00",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-028",
          "horario": "00:05:00"
        },
        {
          "id": "T-111",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "requisito": "RF-05",
      "cenario": "Cenário 1 — fluxo principal (exclusão de SKU com status descontinuado)",
      "fase": "Entrega",
      "dado": "um produto cadastrado com status descontinuado no ERP Nexus, mesmo que possua venda recente na loja e estoque zerado",
      "quando": "o processamento diário avaliar os critérios de exclusão do mix",
      "entao": "o sistema exclui o SKU do mix (flag de mix falsa), registra o motivo de exclusão na camada Gold e não o contabiliza na taxa de ruptura",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-030",
          "horario": "00:05:00"
        },
        {
          "id": "T-070",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "requisito": "RF-06",
      "cenario": "Cenário 1 — fluxo principal (exclusão de produto sazonal fora dos meses de venda)",
      "fase": "Entrega",
      "dado": "um produto constante na lista de sazonais (como protetor solar no inverno ou repelente fora do verão) avaliado em um mês fora da sua época de venda cadastrada na lista",
      "quando": "o processamento diário avaliar os critérios de exclusão do mix",
      "entao": "o sistema exclui o SKU do mix (flag de mix falsa), registra o motivo de exclusão na camada Gold e não o contabiliza na ruptura",
      "ressalva": "Depende do envio da planilha de sazonais pela área de Supply Chain e da definição futura de manutenção da lista.",
      "evidencias": [
        {
          "id": "T-030",
          "horario": "00:05:00"
        },
        {
          "id": "T-032",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-06",
      "cenario": "Cenário 2 — exceção de produto sazonal dentro dos meses de venda",
      "fase": "Entrega",
      "dado": "um produto constante na lista de sazonais avaliado dentro de um mês válido de venda informado na lista",
      "quando": "o processamento diário avaliar a elegibilidade ao mix",
      "entao": "o sistema não aplica exclusão por sazonalidade e mantém o SKU elegível ao mix caso atenda aos demais critérios",
      "ressalva": "Depende do envio da planilha de sazonais pela área de Supply Chain e da definição futura de manutenção da lista.",
      "evidencias": [
        {
          "id": "T-032",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-07",
      "cenario": "Cenário 1 — fluxo principal (manutenção de SKU em promoção no cálculo de ruptura)",
      "fase": "Entrega",
      "dado": "um SKU ativo no mix da loja que esteja em promoção ou encarte e apresente estoque disponível zerado ou negativo na foto das 08:00",
      "quando": "o cálculo diário de ruptura for executado",
      "entao": "o sistema mantém o produto no mix e contabiliza normalmente a ruptura sem aplicar exclusão por item promocional",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-034",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-08",
      "cenario": "Cenário 1 — fluxo principal (tratamento de medicamentos controlados pendente de decisão)",
      "fase": "Levantamento",
      "dado": "um SKU classificado como medicamento controlado no mix da loja com estoque disponível zerado na foto das 08:00",
      "quando": "o cálculo diário de ruptura for executado",
      "entao": "o comportamento (excluir do cálculo conforme posição da Gerente de Supply Chain ou incluir conforme posição da área de Supply Chain) permanece bloqueado até deliberação formal",
      "ressalva": "Regra em aberto na reunião (T-036, T-037, T-038, T-112); critério definitivo pendente de decisão de negócio.",
      "evidencias": [
        {
          "id": "T-036",
          "horario": "00:05:00"
        },
        {
          "id": "T-037",
          "horario": "00:05:00"
        },
        {
          "id": "T-038",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-09",
      "cenario": "Cenário 1 — fluxo principal (loja com entrega diária do CD contabiliza ruptura no 1º dia)",
      "fase": "Entrega",
      "dado": "uma loja da Regional Sul com entrega diária do CD (exceto Pelotas e Rio Grande) e um SKU no mix com estoque disponível zerado na foto do dia D1",
      "quando": "o cálculo diário de ruptura do dia D1 for executado",
      "entao": "o sistema contabiliza a ruptura imediatamente no dia D1",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-042",
          "horario": "00:10:03"
        }
      ]
    },
    {
      "requisito": "RF-09",
      "cenario": "Cenário 2 — exceção de loja com abastecimento semanal no 1º dia zerado (sem ruptura)",
      "fase": "Entrega",
      "dado": "uma loja configurada na regra de abastecimento semanal (Regional Norte, Pelotas ou Rio Grande) com um SKU no mix que zerou o estoque disponível na foto do dia D1 (tendo saldo positivo no dia anterior)",
      "quando": "o cálculo diário de ruptura do dia D1 for executado",
      "entao": "o sistema não contabiliza ruptura no dia D1 por não ter atingido dois dias seguidos zerado",
      "ressalva": "Aplicação da regra por loja (Regional Norte, Pelotas e Rio Grande) sujeita à confirmação da Gerente de Supply Chain com a diretoria.",
      "evidencias": [
        {
          "id": "T-041",
          "horario": "00:05:00"
        },
        {
          "id": "T-104",
          "horario": "00:28:36"
        },
        {
          "id": "T-105",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-09",
      "cenario": "Cenário 3 — exceção de loja com abastecimento semanal no 2º dia seguido zerado (com ruptura)",
      "fase": "Entrega",
      "dado": "uma loja configurada na regra de abastecimento semanal (Regional Norte, Pelotas ou Rio Grande) com um SKU no mix zerado na foto do dia D1 e que permanece zerado na foto do dia D2",
      "quando": "o cálculo diário de ruptura do dia D2 for executado",
      "entao": "o sistema contabiliza a ruptura no dia D2 ao completar dois dias seguidos zerado",
      "ressalva": "Aplicação da regra por loja (Regional Norte, Pelotas e Rio Grande) sujeita à confirmação da Gerente de Supply Chain com a diretoria.",
      "evidencias": [
        {
          "id": "T-041",
          "horario": "00:05:00"
        },
        {
          "id": "T-105",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-09",
      "cenario": "Cenário 4 — exceção de loja com abastecimento semanal reposta antes do 2º dia",
      "fase": "Entrega",
      "dado": "uma loja configurada na regra de abastecimento semanal com um SKU zerado na foto do dia D1 que recebe reposição antes da foto do dia D2 (estoque disponível maior que zero em D2)",
      "quando": "o cálculo diário de ruptura do dia D2 for executado",
      "entao": "o sistema reinicia a contagem de dias zerados e não contabiliza ruptura",
      "ressalva": "Aplicação da regra por loja (Regional Norte, Pelotas e Rio Grande) sujeita à confirmação da Gerente de Supply Chain com a diretoria.",
      "evidencias": [
        {
          "id": "T-041",
          "horario": "00:05:00"
        }
      ]
    },
    {
      "requisito": "RF-10",
      "cenario": "Cenário 1 — fluxo principal (classificação nas faixas 80%, 15% e 5% por loja)",
      "fase": "Entrega",
      "dado": "o histórico de faturamento dos últimos três meses de cada loja individualmente",
      "quando": "o recálculo mensal da Curva ABC for executado no Data Lake",
      "entao": "o sistema ordena os SKUs por faturamento dentro de cada loja e classifica como Curva A os itens que acumulam até 80% do faturamento, Curva B os próximos 15% e Curva C os 5% restantes, permitindo que um mesmo SKU receba curvas distintas em lojas diferentes",
      "ressalva": "Fórmula exata sujeita à conferência com a planilha da Curva ABC a ser enviada pela área de Supply Chain.",
      "evidencias": [
        {
          "id": "T-048",
          "horario": "00:10:03"
        },
        {
          "id": "T-049",
          "horario": "00:10:03"
        },
        {
          "id": "T-073",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "requisito": "RF-11",
      "cenario": "Cenário 1 — fluxo principal (atribuição da categoria Sem categoria)",
      "fase": "Entrega",
      "dado": "um SKU elegível ao mix cujo campo de categoria esteja vazio ou nulo no cadastro de produtos",
      "quando": "os dados forem processados na camada Gold e exibidos no painel Interact",
      "entao": "o sistema mantém o produto no cálculo e o classifica sob a categoria 'Sem categoria', sem descartá-lo",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-075",
          "horario": "00:22:24"
        },
        {
          "id": "T-076",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "requisito": "RF-12",
      "cenario": "Cenário 1 — fluxo principal (exibição segmentada, metas e filtros no painel)",
      "fase": "Entrega",
      "dado": "a camada Gold atualizada diariamente e um usuário autenticado no painel do Interact",
      "quando": "o usuário acessar o painel de ruptura de estoque",
      "entao": "o painel exibe o indicador de ruptura por loja, região, categoria e curva ABC com referência às metas (< 3% geral e < 2% curva A), apresenta a listagem de produtos em ruptura e permite filtrar por loja, regional, categoria, curva ABC e fornecedor",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-016",
          "horario": "00:00:00"
        },
        {
          "id": "T-046",
          "horario": "00:10:03"
        },
        {
          "id": "T-086",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-13",
      "cenario": "Cenário 1 — perfil Gerente de Loja",
      "fase": "Entrega",
      "dado": "um usuário autenticado com perfil de gerente de loja vinculado a uma loja específica na tabela de permissões",
      "quando": "o usuário consultar o painel de ruptura no Interact",
      "entao": "o sistema aplica segurança por linha e exibe exclusivamente os indicadores e produtos em ruptura da sua própria loja, bloqueando o acesso às demais lojas",
      "ressalva": "Depende do envio da lista de vínculo usuário-loja pela Gerente de Supply Chain.",
      "evidencias": [
        {
          "id": "T-088",
          "horario": "00:28:36"
        },
        {
          "id": "T-089",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-13",
      "cenario": "Cenário 2 — perfil Gerente Regional",
      "fase": "Entrega",
      "dado": "um usuário autenticado com perfil de gerente regional (Norte ou Sul)",
      "quando": "o usuário consultar o painel de ruptura no Interact",
      "entao": "o sistema aplica segurança por linha e exibe exclusivamente os dados das lojas pertencentes à sua regional, bloqueando o acesso à outra regional",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-088",
          "horario": "00:28:36"
        },
        {
          "id": "T-089",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-13",
      "cenario": "Cenário 3 — perfis Supply Chain e Diretoria",
      "fase": "Entrega",
      "dado": "um usuário autenticado com perfil de Supply Chain ou Diretoria",
      "quando": "o usuário consultar o painel de ruptura no Interact",
      "entao": "o sistema exibe os dados consolidados e detalhados de todas as 120 lojas e das duas regionais sem restrição de linha",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-088",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-14",
      "cenario": "Cenário 1 — fluxo principal (disparo de e-mail para Curva A zerada)",
      "fase": "Entrega",
      "dado": "um produto classificado na Curva A de uma loja cujo estoque disponível zere na apuração diária",
      "quando": "o processamento diário identificar que o produto da Curva A zerou",
      "entao": "um e-mail de alerta é enviado ao gerente da respectiva loja informando o produto zerado",
      "ressalva": "Ferramenta de disparo, remetente, template e horário exato de envio não definidos na reunião.",
      "evidencias": [
        {
          "id": "T-091",
          "horario": "00:28:36"
        },
        {
          "id": "T-092",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RF-14",
      "cenario": "Cenário 2 — exceção de itens Curva B ou C zerados (não dispara alerta)",
      "fase": "Entrega",
      "dado": "um produto classificado na Curva B ou Curva C da loja cujo estoque disponível zere na apuração diária",
      "quando": "o processamento diário identificar que o produto zerou",
      "entao": "nenhum e-mail de alerta individual de Curva A é enviado ao gerente da loja",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-091",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RNF-01",
      "cenario": "Cenário 1 — fluxo principal (disponibilidade das tabelas Bronze do ERP Nexus)",
      "fase": "Levantamento",
      "dado": "as rotinas de ingestão do ERP Nexus [CONFIRMADO: Nexus] para a camada Bronze do Data Lake",
      "quando": "o pipeline diário acessar as bases de origem",
      "entao": "estão disponíveis na camada Bronze as tabelas de estoque diário (por loja e SKU), cadastro de produtos e vendas por loja, acrescidas da origem confirmada do estoque reservado para e-commerce",
      "ressalva": "Localização técnica do campo de estoque reservado para e-commerce pendente de verificação na camada Bronze.",
      "evidencias": [
        {
          "id": "T-054",
          "horario": "00:15:54"
        },
        {
          "id": "T-056",
          "horario": "00:15:54"
        }
      ]
    },
    {
      "requisito": "RNF-02",
      "cenario": "Cenário 1 — fluxo principal (geração das tabelas detalhada e agregada na camada Gold)",
      "fase": "Entrega",
      "dado": "o processamento diário concluído na camada Gold do Data Lake",
      "quando": "as tabelas de saída forem persistidas para consumo do BI",
      "entao": "a tabela detalhada contém exatamente uma linha por SKU, loja e dia com os campos flag de mix, flag de ruptura e motivo de exclusão, e a visão agregada consolida os dados por dia, loja, região, categoria e curva ABC",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-070",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "requisito": "RNF-03",
      "cenario": "Cenário 1 — fluxo principal (disponibilidade de série histórica de 12 meses)",
      "fase": "Levantamento",
      "dado": "o Data Lake com ingestão diária iniciada em março de 2026 e a demanda de exibição de 12 meses no painel até o fim de fevereiro de 2027",
      "quando": "a carga histórica do ERP Nexus for avaliada e executada",
      "entao": "o painel disponibiliza 12 meses de histórico caso o ERP Nexus disponha dos registros anteriores a março de 2026 no prazo acordado",
      "ressalva": "Risco de o ERP Nexus armazenar apenas posição mensal anterior a março de 2026 e impacto no prazo de fim de fevereiro de 2027.",
      "evidencias": [
        {
          "id": "T-058",
          "horario": "00:15:54"
        },
        {
          "id": "T-059",
          "horario": "00:15:54"
        },
        {
          "id": "T-060",
          "horario": "00:15:54"
        },
        {
          "id": "T-109",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "requisito": "RNF-04",
      "cenario": "Cenário 1 — fluxo principal (retenção de 3 anos nas camadas Silver e Gold)",
      "fase": "Entrega",
      "dado": "os dados gravados nas camadas Silver e Gold do Data Lake",
      "quando": "a política de ciclo de vida e retenção for aplicada",
      "entao": "os dados permanecem armazenados e acessíveis nas camadas Silver e Gold por 3 anos, enquanto os dados da camada Bronze de estoque seguem para armazenamento frio após o prazo em dias a ser confirmado",
      "ressalva": "Quantidade exata de dias de retenção na camada Bronze de estoque ficou [inaudível] na gravação (T-062).",
      "evidencias": [
        {
          "id": "T-062",
          "horario": "00:15:54"
        }
      ]
    },
    {
      "requisito": "RNF-05",
      "cenario": "Cenário 1 — fluxo principal (encadeamento de horários entre Nexus, Data Lake e Interact)",
      "fase": "Entrega",
      "dado": "o fechamento do inventário noturno no ERP Nexus às 07:00",
      "quando": "a janela diária de processamento for executada",
      "entao": "o Data Lake realiza a extração às 07:30, conclui a carga da camada Gold até as 09:00 e o painel do Interact executa a atualização agendada via conector às 09:30",
      "ressalva": "Nenhuma",
      "evidencias": [
        {
          "id": "T-064",
          "horario": "00:15:54"
        },
        {
          "id": "T-084",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "requisito": "RNF-06",
      "cenario": "Cenário 1 — fluxo principal (suporte à volumetria diária dentro do limite do conector)",
      "fase": "Levantamento",
      "dado": "uma volumetria diária estimada em aproximadamente 1 milhão de linhas por dia na tabela detalhada (120 lojas multiplicadas por cerca de 8.000 SKUs)",
      "quando": "o conector do Interact consultar a camada Gold para carregar ou filtrar o painel",
      "entao": "as consultas respeitam o limite técnico de linhas por consulta do conector do Interact sem truncamento ou falha de carregamento",
      "ressalva": "Limite exato de linhas por consulta do conector Interact interrompido por queda de conexão (T-094) e pendente de confirmação.",
      "evidencias": [
        {
          "id": "T-093",
          "horario": "00:28:36"
        },
        {
          "id": "T-094",
          "horario": "00:28:36"
        },
        {
          "id": "T-097",
          "horario": "00:28:36"
        }
      ]
    }
  ],
  "escopo": [
    {
      "classificacao": "Escopo previsto",
      "assunto": "Cálculo diário de ruptura nas 120 lojas no Data Lake e painel no Interact (Fase 1)",
      "tratamento": "Incluído na primeira entrega do projeto: cálculo diário no Data Lake (camadas Bronze, Silver e Gold), cálculo mensal da Curva ABC por loja, painel no Interact com visões por loja, regional, categoria e curva ABC, listagem de produtos em ruptura, filtros obrigatórios, controle de acesso por perfil (RLS) e alerta por e-mail para ruptura em Curva A.",
      "evidencias": [
        {
          "id": "T-016",
          "horario": "00:00:00"
        },
        {
          "id": "T-070",
          "horario": "00:22:24"
        },
        {
          "id": "T-086",
          "horario": "00:28:36"
        },
        {
          "id": "T-088",
          "horario": "00:28:36"
        },
        {
          "id": "T-091",
          "horario": "00:28:36"
        },
        {
          "id": "T-114",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "classificacao": "Fase 2",
      "assunto": "Cálculo de venda perdida com ruptura (média de venda dos últimos 28 dias vezes os dias em ruptura)",
      "tratamento": "Reconhecido na reunião como demanda futura e explicitamente postergado para a segunda fase do projeto, priorizando na Fase 1 a entrega correta do indicador de ruptura.",
      "evidencias": [
        {
          "trecho": "Analista de Requisitos, eu queria ver também quanto a gente perde de venda com a ruptura. Média de venda dos últimos 28 dias vezes os dias em ruptura."
        },
        {
          "trecho": "Não, deixa pra segunda fase. Primeiro o indicador certo."
        },
        {
          "id": "T-114",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "classificacao": "Fora do escopo",
      "assunto": "Indicadores de ruptura no Centro de Distribuição (CD), ruptura no e-commerce e previsão de demanda",
      "tratamento": "Explicitamente excluídos do escopo do projeto, pois o CD possui indicador próprio, o e-commerce pertence a outra equipe e previsão de demanda não faz parte desta iniciativa.",
      "evidencias": [
        {
          "trecho": "Não entra. O CD tem indicador próprio, e o e-commerce é outro time. Previsão de demanda também não é desse projeto."
        },
        {
          "id": "T-114",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "classificacao": "Já encaminhado/esclarecido",
      "assunto": "Permanência de produtos em promoção no cálculo e agrupamento de itens sem categoria cadastrada como 'Sem categoria'",
      "tratamento": "Esclarecido e aprovado na reunião que produtos em promoção permanecem no cálculo de ruptura normalmente e produtos sem categoria no cadastro são mantidos sob a categoria 'Sem categoria' para cobrança cadastral.",
      "evidencias": [
        {
          "id": "T-034",
          "horario": "00:05:00"
        },
        {
          "id": "T-075",
          "horario": "00:22:24"
        },
        {
          "id": "T-076",
          "horario": "00:22:24"
        }
      ]
    },
    {
      "classificacao": "Fora do roteiro",
      "assunto": "Problema operacional de produtos vencidos na prateleira na Regional Sul",
      "tratamento": "Relatado pela Gerente Regional Sul como problema operacional em que itens vencidos constam no saldo de estoque mas não podem ser vendidos; a Gerente de Supply Chain esclareceu tratar-se de outro assunto fora do indicador de ruptura, recomendando apenas o registro.",
      "evidencias": [
        {
          "trecho": "no Sul a gente tem muito problema de produto vencido na prateleira. Ele conta como estoque, mas não dá pra vender."
        },
        {
          "trecho": "Isso é outro assunto, <GERENTE_REGIONAL_SUL>, mas é bom registrar."
        }
      ]
    },
    {
      "classificacao": "Fora do roteiro",
      "assunto": "Autorização de gravação e transcrição da reunião e aviso de entrada posterior da área de BI",
      "tratamento": "Consentimento expresso obtido dos participantes presentes para gravação e transcrição da reunião para levantamento de requisitos.",
      "evidencias": [
        {
          "id": "T-008",
          "horario": "00:00:00"
        },
        {
          "id": "T-009",
          "horario": "00:00:00"
        },
        {
          "id": "T-010",
          "horario": "00:00:00"
        },
        {
          "id": "T-011",
          "horario": "00:00:00"
        }
      ]
    }
  ],
  "cobertura_roteiro": [
    {
      "pergunta": "Eixo temático: Regras e perfis",
      "cobertura": "Respondida",
      "o_que_faltou": "Envio da lista de vínculo usuário-loja pela Gerente de Supply Chain para configuração do RLS no Interact.",
      "pergunta_follow_up": "Quando a lista atualizada de vínculo entre gerentes e suas respectivas lojas será enviada ao time de BI para configurar a segurança por linha (RLS) no Interact?",
      "evidencias": [
        {
          "id": "T-013",
          "horario": "00:00:00"
        },
        {
          "id": "T-020",
          "horario": "00:00:00"
        },
        {
          "id": "T-022",
          "horario": "00:05:00"
        },
        {
          "id": "T-086",
          "horario": "00:28:36"
        },
        {
          "id": "T-088",
          "horario": "00:28:36"
        },
        {
          "id": "T-089",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Regras e exceções",
      "cobertura": "Parcial",
      "o_que_faltou": "Definição sobre inclusão ou exclusão de medicamentos controlados no cálculo (Em aberto) e aprovação da diretoria para aplicar a regra de dois dias zerado por loja (Regional Norte, Pelotas e Rio Grande).",
      "pergunta_follow_up": "A diretoria aprovou a regra de carência de dois dias zerado por loja para a Regional Norte, Pelotas e Rio Grande, e qual será a decisão final sobre incluir ou excluir medicamentos controlados do cálculo?",
      "evidencias": [
        {
          "id": "T-036",
          "horario": "00:05:00"
        },
        {
          "id": "T-037",
          "horario": "00:05:00"
        },
        {
          "id": "T-041",
          "horario": "00:05:00"
        },
        {
          "id": "T-075",
          "horario": "00:22:24"
        },
        {
          "id": "T-104",
          "horario": "00:28:36"
        },
        {
          "id": "T-112",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Pré-condições e bloqueios",
      "cobertura": "Parcial",
      "o_que_faltou": "Alinhamento formal da divergência sobre a janela de vendas do mix (60 dias vs. 90 dias retomado no resumo final), envio da lista de sazonais com definição de manutenção e confirmação do limite de linhas do conector do Interact.",
      "pergunta_follow_up": "Confirma-se que a janela vigente para composição do mix é de 60 dias (e não 90 dias), como será mantida a lista de produtos sazonais após o envio inicial, e qual é o limite exato de linhas por consulta do conector do Interact?",
      "evidencias": [
        {
          "id": "T-024",
          "horario": "00:05:00"
        },
        {
          "id": "T-032",
          "horario": "00:05:00"
        },
        {
          "id": "T-077",
          "horario": "00:22:24"
        },
        {
          "id": "T-094",
          "horario": "00:28:36"
        },
        {
          "id": "T-112",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Prazos e valores",
      "cobertura": "Parcial",
      "o_que_faltou": "Conferência da regra da curva ABC com a planilha de Supply Chain e verificação da viabilidade de carga histórica de 12 meses no ERP Nexus para o prazo de fim de fevereiro de 2027.",
      "pergunta_follow_up": "O ERP Nexus dispõe da posição diária de estoque dos últimos 12 meses para viabilizar a carga histórica dentro do prazo de fim de fevereiro de 2027, e a planilha da curva ABC já foi conferida?",
      "evidencias": [
        {
          "id": "T-026",
          "horario": "00:05:00"
        },
        {
          "id": "T-046",
          "horario": "00:10:03"
        },
        {
          "id": "T-048",
          "horario": "00:10:03"
        },
        {
          "id": "T-073",
          "horario": "00:22:24"
        },
        {
          "id": "T-108",
          "horario": "00:33:43"
        },
        {
          "id": "T-109",
          "horario": "00:33:43"
        },
        {
          "id": "T-111",
          "horario": "00:33:43"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Integrações",
      "cobertura": "Parcial",
      "o_que_faltou": "Identificação da tabela origem no Data Lake onde consta o estoque reservado para retirada de e-commerce.",
      "pergunta_follow_up": "Em qual tabela da camada Bronze do Data Lake está armazenado o estoque reservado para retirada de e-commerce e como ele se relaciona com a tabela diária de estoque do Nexus?",
      "evidencias": [
        {
          "id": "T-016",
          "horario": "00:00:00"
        },
        {
          "id": "T-054",
          "horario": "00:15:54"
        },
        {
          "id": "T-056",
          "horario": "00:15:54"
        },
        {
          "id": "T-064",
          "horario": "00:15:54"
        },
        {
          "id": "T-070",
          "horario": "00:22:24"
        },
        {
          "id": "T-084",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Notificações",
      "cobertura": "Parcial",
      "o_que_faltou": "Definição técnica do mecanismo de disparo, remetente, template e horário do alerta por e-mail ao gerente da loja quando um item da curva A zerar.",
      "pergunta_follow_up": "Qual ferramenta será responsável pelo disparo do alerta por e-mail aos gerentes de loja quando um item curva A zerar (Interact ou pipeline do Data Lake) e qual deve ser o conteúdo e horário do envio?",
      "evidencias": [
        {
          "id": "T-091",
          "horario": "00:28:36"
        },
        {
          "id": "T-092",
          "horario": "00:28:36"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Auditoria",
      "cobertura": "Parcial",
      "o_que_faltou": "Confirmação do prazo exato em dias de retenção quente na camada Bronze de estoque antes da movimentação para armazenamento frio (trecho inaudível).",
      "pergunta_follow_up": "Qual é o prazo exato em dias em que os dados permanecem na camada Bronze de estoque antes de serem movidos para o armazenamento frio?",
      "evidencias": [
        {
          "id": "T-062",
          "horario": "00:15:54"
        }
      ]
    },
    {
      "pergunta": "Eixo temático: Escopo",
      "cobertura": "Respondida",
      "o_que_faltou": "",
      "pergunta_follow_up": "",
      "evidencias": [
        {
          "id": "T-098",
          "horario": "00:28:36"
        },
        {
          "id": "T-100",
          "horario": "00:28:36"
        },
        {
          "id": "T-102",
          "horario": "00:28:36"
        },
        {
          "id": "T-114",
          "horario": "00:33:43"
        }
      ]
    }
  ],
  "pendencias": []
}
```
