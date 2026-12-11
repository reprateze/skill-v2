# Transcrição da reunião
Reunião: Painel de Ruptura de Estoque
Participantes: Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio), Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul), Analista de Requisitos, Gerente de Supply Chain (Cliente / Área de Negócio), Engenharia de Dados, BI (Interact)
Duração: 00:00:00 a 00:33:43
Falas: 116 (T-005 a T-122)
Removidos pelo script: 6 fala(s) de ruído (a numeração tem buracos de propósito; lista em limpeza.md)
<!-- IDs [T-XXX] gerados por script. Não renumerar, não juntar nem dividir falas. -->

[T-005] [00:00:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Agora tá bom.

[T-006] [00:00:00] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): Bom dia, aqui é o <GERENTE_REGIONAL_NORTE>, gerente regional Norte, tô aqui na sala três com a <GERENTE_REGIONAL_SUL>, da regional Sul.

[T-007] [00:00:00] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): Oi, bom dia, <GERENTE_REGIONAL_SUL> falando.

[T-008] [00:00:00] Analista de Requisitos: Ótimo, bom dia a vocês. A Engenharia de Dados, da engenharia de dados, entra daqui a pouco, e o BI, do BI, entra mais pro fim. Só avisando que a reunião tá sendo gravada e transcrita, pra eu montar o documento de requisitos. Tudo bem pra todo mundo?

[T-009] [00:00:00] Gerente de Supply Chain (Cliente / Área de Negócio): Tudo bem.

[T-010] [00:00:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Pode gravar.

[T-011] [00:00:00] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): Sem problema. Aqui é o <GERENTE_REGIONAL_NORTE>, tudo bem pra nós dois.

[T-012] [00:00:00] Analista de Requisitos: Então, eu sou o Analista de Requisitos, analista de requisitos. O objetivo hoje é entender o indicador de ruptura de estoque nas lojas, as regras de cálculo, de onde vêm os dados e o que vocês querem ver no painel. Gerente de Supply Chain, você começa pelo contexto?

[T-013] [00:00:00] Gerente de Supply Chain (Cliente / Área de Negócio): Começo. Eu sou a Gerente de Supply Chain, gerente de supply chain da <EMPRESA_CLIENTE>. A gente tem cento e vinte lojas, divididas em duas regionais, a Norte e a Sul. Hoje a ruptura é medida numa planilha que o Supply Chain, responsável pela planilha de ruptura monta toda segunda-feira, e ela tá em torno de quatro e meio por cento, o que é alto pro setor.

[T-014] [00:00:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): E é uma planilha bem pesada, viu. Eu tiro o relatório de estoque do Nexus, que é o nosso ERP, cruzo com o cadastro de produtos e com as vendas. Levo quase um dia inteiro.

[T-015] [00:00:00] Analista de Requisitos: Nexus é o ERP de vocês, certo? E o objetivo do projeto, Gerente de Supply Chain?

[T-016] [00:00:00] Gerente de Supply Chain (Cliente / Área de Negócio): Tirar isso da planilha. Calcular no Data Lake, todo dia, e mostrar no Interact, por loja, por região, por categoria e por curva ABC. E eu quero ver a lista dos produtos em ruptura, pra cobrar a reposição.

[T-017] [00:00:00] Analista de Requisitos: Então: cálculo diário no Data Lake, painel no Interact e lista de produtos em ruptura. Isso?

[T-018] [00:00:00] Gerente de Supply Chain (Cliente / Área de Negócio): Isso.

[T-019] [00:00:00] Analista de Requisitos: Vamos pra regra. O que é ruptura pra vocês?

[T-020] [00:00:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Ruptura é quando o produto tá no mix da loja e o estoque disponível tá zerado. Zero ou negativo, que às vezes o sistema deixa negativo por erro de baixa.

[T-021] [00:00:00] Analista de Requisitos: Estoque disponível é o estoque físico?

[T-022] [00:05:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Não. É o físico menos o que tá reservado pro e-commerce, a retirada na loja. Se tem duas unidades e as duas tão reservadas pra retirada, pro cliente do balcão é ruptura.

[T-023] [00:05:00] Analista de Requisitos: Físico menos reservado. E o que é estar no mix da loja?

[T-024] [00:05:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): SKU ativo no cadastro e que teve pelo menos uma venda naquela loja nos últimos 90 dias.

[T-025] [00:05:00] Analista de Requisitos: Ativo no cadastro e com venda nos últimos 90 dias, por loja. E o cálculo é por SKU e loja?

[T-026] [00:05:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Isso. A unidade é o par SKU e loja. A taxa é o número de pares em ruptura dividido pelo número de pares no mix, vezes cem.

[T-027] [00:05:00] Analista de Requisitos: E em que momento do dia vocês olham o estoque?

[T-028] [00:05:00] Gerente de Supply Chain (Cliente / Área de Negócio): A foto do estoque é tirada às 8 da manhã, depois que o inventário noturno termina.

[T-029] [00:05:00] Analista de Requisitos: Tem produto que fica fora do cálculo?

[T-030] [00:05:00] Gerente de Supply Chain (Cliente / Área de Negócio): Tem. Produto fora de linha, que tá com status descontinuado no cadastro, sai. E sazonal fora de época sai também, tipo protetor solar no inverno, repelente fora do verão.

[T-031] [00:05:00] Analista de Requisitos: Como eu sei o que é sazonal e qual a época?

[T-032] [00:05:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Não tem isso no cadastro. Eu tenho uma lista na minha planilha, com o produto e os meses de venda. Posso mandar.

[T-033] [00:05:00] Analista de Requisitos: Então a lista de sazonais vem de você, e depois a gente vê como manter. E produto em promoção?

[T-034] [00:05:00] Gerente de Supply Chain (Cliente / Área de Negócio): Produto em promoção não sai do cálculo. Ruptura em promoção é a pior que tem, o cliente vem pelo encarte e não acha.

[T-035] [00:05:00] Analista de Requisitos: Promoção não sai. E medicamento controlado?

[T-036] [00:05:00] Gerente de Supply Chain (Cliente / Área de Negócio): Controlado fica fora. A reposição dele depende de receita, de livro de registro, não é falha de abastecimento.

[T-037] [00:05:00] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Aí eu discordo, Gerente de Supply Chain. Controlado zerado é ruptura sim, o cliente sai sem o remédio. Pra mim tem que entrar.

[T-038] [00:05:00] Gerente de Supply Chain (Cliente / Área de Negócio): Hum. Deixa a gente ver isso depois, não vamos travar aqui.

[T-039] [00:05:00] Analista de Requisitos: Tá, vou deixar os controlados como ponto em aberto.

[T-040] [00:05:00] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): Analista de Requisitos, aqui é o <GERENTE_REGIONAL_NORTE>. Uma coisa importante pro Norte: lá o caminhão do CD vai uma vez por semana. Zerou na segunda, só repõe na sexta. Se contar todo dia, o Norte fica sempre vermelho.

[T-041] [00:05:00] Gerente de Supply Chain (Cliente / Área de Negócio): A gente discutiu isso com a diretoria. Pra regional Norte, só conta ruptura se o SKU ficar zerado dois dias seguidos. Eu acho que foi aprovado, mas preciso confirmar com o diretor de operações.

[T-042] [00:10:03] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): <GERENTE_REGIONAL_SUL> falando. No Sul a entrega é diária, então conta normal, todo dia.

[T-043] [00:10:03] Analista de Requisitos: Então: no Norte, ruptura só se ficar zerado dois dias seguidos, a confirmar com a diretoria. No Sul, conta todo dia.

[T-044] [00:10:03] Gerente de Supply Chain (Cliente / Área de Negócio): Isso.

[T-045] [00:10:03] Analista de Requisitos: E meta, vocês têm?

[T-046] [00:10:03] Gerente de Supply Chain (Cliente / Área de Negócio): Meta geral é abaixo de 3%. Pra curva A, abaixo de 2%.

[T-047] [00:10:03] Analista de Requisitos: E como vocês calculam a curva ABC?

[T-048] [00:10:03] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Pelo faturamento da loja nos últimos três meses. A é o que soma 80% do faturamento, B os próximos 15% e C o resto. Eu recalculo todo mês.

[T-049] [00:10:03] Analista de Requisitos: Curva por loja, então? Um produto pode ser A numa loja e C em outra?

[T-050] [00:10:03] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Pode. É por loja.

[T-051] [00:10:03] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): <GERENTE_REGIONAL_NORTE> aqui. No Norte o perfil é bem diferente, então faz sentido ser por loja.

[T-052] [00:15:54] Engenharia de Dados: Oi, gente, desculpa, tava em outra reunião. Engenharia de Dados, engenharia de dados.

[T-053] [00:15:54] Analista de Requisitos: Oi, Engenharia de Dados! A reunião tá sendo gravada, tudo bem? Resumindo: ruptura é SKU no mix da loja com estoque disponível zerado ou negativo, foto às 8, e queremos calcular no lake. O que já existe?

[T-054] [00:15:54] Engenharia de Dados: Tudo bem gravar. Então, no lake a gente tem na bronze a tabela de estoque do nexo, a de cadastro de produto e a de vendas por loja. A de estoque é a posição diária, por loja e SKU.

[T-055] [00:15:54] Analista de Requisitos: E ela tem o estoque reservado pro e-commerce?

[T-056] [00:15:54] Engenharia de Dados: Isso eu não sei. O físico vem com certeza. O reservado talvez esteja em outra tabela, de pedidos do e-commerce. Eu teria que olhar.

[T-057] [00:15:54] Analista de Requisitos: Fica como pendência técnica. E desde quando tem estoque no lake?

[T-058] [00:15:54] Engenharia de Dados: A ingestão de estoque começou em março de 2026. Antes disso não tem.

[T-059] [00:15:54] Gerente de Supply Chain (Cliente / Área de Negócio): Mas eu quero ver 12 meses no painel.

[T-060] [00:15:54] Engenharia de Dados: Aí precisa de uma carga histórica do Nexus, que é um item separado, com prazo próprio. Não sei se o Nexus guarda a posição diária antiga, talvez só a mensal.

[T-061] [00:15:54] Analista de Requisitos: Então a carga histórica é uma dependência, e existe o risco de só ter posição mensal antes de março. E quanto tempo o dado fica guardado?

[T-062] [00:15:54] Engenharia de Dados: A bronze de estoque fica [inaudível] dias, depois vai pro armazenamento frio. Na silver e na gold são três anos.

[T-063] [00:15:54] Analista de Requisitos: Silver e gold três anos. E a carga é diária?

[T-064] [00:15:54] Engenharia de Dados: Diária. O Nexus fecha o inventário noturno às 7, a gente puxa às 7 e meia e a gold fica pronta até as 9.

[T-065] [00:15:54] Analista de Requisitos: Perfeito, bate com a foto das 8.

[T-066] [00:15:54] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): <GERENTE_REGIONAL_NORTE> aqui, desculpa a interrupção, alguém viu o jogo ontem? Que vergonha aquele segundo tempo.

[T-067] [00:15:54] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Nem me fala, desliguei a TV no intervalo.

[T-068] [00:15:54] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): Pois é. Bom, voltando.

[T-069] [00:22:24] Analista de Requisitos: Engenharia de Dados, como você imagina a gold?

[T-070] [00:22:24] Engenharia de Dados: Uma tabela detalhada, uma linha por SKU, loja e dia, com a flag de mix, a flag de ruptura e o motivo de exclusão, e uma visão agregada por dia, loja, região, categoria e curva.

[T-071] [00:22:24] Analista de Requisitos: E a curva ABC, vocês calculam no lake?

[T-072] [00:22:24] Engenharia de Dados: Dá pra calcular, a gente tem a venda. Mas aí a regra tem que ser exatamente a do Supply Chain, responsável pela planilha de ruptura.

[T-073] [00:22:24] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Faturamento dos últimos três meses, por loja, 80, 15 e 5. Eu mando a planilha pra conferir.

[T-074] [00:22:24] Analista de Requisitos: E erro de cadastro, tipo produto sem categoria?

[T-075] [00:22:24] Engenharia de Dados: Tem bastante produto sem categoria. Eu sugiro jogar numa categoria Sem categoria, em vez de tirar.

[T-076] [00:22:24] Gerente de Supply Chain (Cliente / Área de Negócio): Concordo, não tira. Mostra como Sem categoria que aí eu cobro o cadastro.

[T-077] [00:22:24] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Analista de Requisitos, voltando naquele ponto do mix. Na verdade é 60 dias, não 90. Noventa era a regra antiga, mudou no ano passado.

[T-078] [00:22:24] Gerente de Supply Chain (Cliente / Área de Negócio): Isso, 60. Eu tinha esquecido também.

[T-079] [00:22:24] Analista de Requisitos: Corrigindo então: no mix, SKU ativo com venda na loja nos últimos 60 dias.

[T-080] [00:22:24] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): <GERENTE_REGIONAL_SUL> falando. Uma coisa que não é bem do indicador: no Sul a gente tem muito problema de produto vencido na prateleira. Ele conta como estoque, mas não dá pra vender.

[T-081] [00:22:24] Gerente de Supply Chain (Cliente / Área de Negócio): Isso é outro assunto, <GERENTE_REGIONAL_SUL>, mas é bom registrar.

[T-082] [00:28:36] BI (Interact): Bom dia, pessoal, cheguei. BI, do BI.

[T-083] [00:28:36] Analista de Requisitos: Oi, BI. Tá sendo gravada, tudo bem? A gente precisa do painel no Interact lendo da gold, atualizado todo dia.

[T-084] [00:28:36] BI (Interact): Tudo bem. O Interact lê da gold pelo conector. Eu agendo a atualização às 9 e meia, depois da gold.

[T-085] [00:28:36] Analista de Requisitos: E os filtros?

[T-086] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Loja, regional, categoria, curva ABC e fornecedor.

[T-087] [00:28:36] Analista de Requisitos: E quem vê o quê?

[T-088] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Gerente de loja vê só a loja dele. Gerente regional vê a regional. Supply e diretoria veem tudo.

[T-089] [00:28:36] BI (Interact): Isso eu faço com segurança por linha. Preciso da lista de qual usuário é gerente de qual loja.

[T-090] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Eu te mando essa lista.

[T-091] [00:28:36] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Ah, e seria bom o gerente da loja receber um e-mail quando um produto curva A zerar.

[T-092] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Isso, isso é importante.

[T-093] [00:28:36] Analista de Requisitos: Tá. BI, e o volume? São 120 lojas vezes uns 8 mil SKUs por dia.

[T-094] [00:28:36] BI (Interact): Dá quase um milhão de linhas por dia na detalhada. O conector do Interact tem um limite de linhas por consulta, acho que é de

[T-095] [00:28:36] Analista de Requisitos: BI? Acho que caiu.

[T-096] [00:28:36] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Caiu, a bolinha dele ficou cinza.

[T-097] [00:28:36] Analista de Requisitos: Tá, depois eu confirmo com ele esse limite.

[T-098] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Analista de Requisitos, eu queria ver também quanto a gente perde de venda com a ruptura. Média de venda dos últimos 28 dias vezes os dias em ruptura.

[T-099] [00:28:36] Analista de Requisitos: Isso entra agora?

[T-100] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Não, deixa pra segunda fase. Primeiro o indicador certo.

[T-101] [00:28:36] Analista de Requisitos: Venda perdida na fase dois. E ruptura no CD e no e-commerce?

[T-102] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Não entra. O CD tem indicador próprio, e o e-commerce é outro time. Previsão de demanda também não é desse projeto.

[T-103] [00:28:36] Microfone compartilhado - <GERENTE_REGIONAL_NORTE> (Gerente Regional Norte) e <GERENTE_REGIONAL_SUL> (Gerente Regional Sul): <GERENTE_REGIONAL_SUL> aqui. Voltando lá na regra do Norte: no Sul tem duas lojas que também recebem só uma vez por semana, Pelotas e Rio Grande. Elas deviam ter a mesma regra dos dois dias?

[T-104] [00:28:36] Gerente de Supply Chain (Cliente / Área de Negócio): Boa, <GERENTE_REGIONAL_SUL>. Eu acho que sim, mas aí a regra vira por loja, não por regional. Vou levar isso junto pra diretoria.

[T-105] [00:28:36] Analista de Requisitos: Anotado: a regra dos dois dias pode passar a ser por loja, com Pelotas e Rio Grande, a confirmar com a diretoria.

[T-107] [00:28:36] Analista de Requisitos: Sem problema, BI. Depois te pergunto daquele limite.

[T-108] [00:33:43] Gerente de Supply Chain (Cliente / Área de Negócio): E prazo: eu queria o painel até o fim de fevereiro de 2027. Em março tem a convenção de gerentes.

[T-109] [00:33:43] Engenharia de Dados: Sem a carga histórica dá. Com os 12 meses, depende do Nexus.

[T-110] [00:33:43] Analista de Requisitos: Deixa eu resumir. Ruptura é o par SKU e loja no mix com estoque disponível zerado ou negativo, físico menos reservado, na foto das 6 da manhã.

[T-111] [00:33:43] Gerente de Supply Chain (Cliente / Área de Negócio): Às 8, Analista de Requisitos, não às 6. O inventário noturno só termina às 7.

[T-112] [00:33:43] Analista de Requisitos: Às 8, corrigido. Mix é SKU ativo com venda nos últimos 90 dias na loja. Saem fora de linha e sazonal fora de época. Promoção fica. Controlado em aberto. Norte só conta com dois dias zerado, a confirmar.

[T-113] [00:33:43] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Isso.

[T-114] [00:33:43] Analista de Requisitos: Meta 3% geral e 2% na curva A, curva por loja. Painel com filtros por loja, regional, categoria, curva e fornecedor, acesso por perfil. Venda perdida na fase dois. CD, e-commerce e previsão de demanda fora.

[T-115] [00:33:43] Gerente de Supply Chain (Cliente / Área de Negócio): Perfeito.

[T-116] [00:33:43] Analista de Requisitos: Pendências: Supply Chain, responsável pela planilha de ruptura manda a lista de sazonais e a planilha da curva. Gerente de Supply Chain confirma a regra do Norte e de Pelotas e Rio Grande com a diretoria, e manda a lista de gerentes pro BI. Engenharia de Dados vê o estoque reservado e a carga histórica. E eu confirmo o limite do conector com o BI.

[T-117] [00:33:43] Gerente de Supply Chain (Cliente / Área de Negócio): É isso. Obrigada, pessoal.

[T-118] [00:33:43] Analista de Requisitos: Obrigado a todos. Encerramos por aqui.

[T-120] [00:33:43] Gerente de Supply Chain (Cliente / Área de Negócio): Supply Chain, responsável pela planilha de ruptura, fica um minuto. Vamos almoçar naquele japonês hoje?

[T-121] [00:33:43] Supply Chain, responsável pela planilha de ruptura (Cliente / Área de Negócio): Bora, meio-dia e meia?

[T-122] [00:33:43] Gerente de Supply Chain (Cliente / Área de Negócio): Fechado. Analista de Requisitos, pode parar a gravação.
