# Investigação: Síria e saltos de crédito, com a fonte do FMI

Data: 2026-12-24. Pedido do Luciano no portão da Fase 1. **Nada mudou na amostra nem no código**, e nenhum modelo foi rodado. Auditada depois, com ressalvas; as correções estão na seção 5.

## Fontes e método

- **FMI, histórico:** *International Financial Statistics* (IFS), pelo espelho DBnomics, atualizado em 2025-08-25.
- **FMI, atual:** *Monetary and Financial Statistics* (MFS), API oficial `api.imf.org`, para os 10 países com salto suspeito.
- **Banco Mundial:** o mesmo arquivo do WDI da Fase 1. O crédito em moeda local foi obtido multiplicando a razão pelo PIB do WDI.
- **Cobertura:** a comparação do crédito alcança 2.627 das 2.875 observações da amostra; a do PIB, 2.047.
- Arquivos baixados e scripts em `data/v2/raw/fmi_investigacao/`, fora do git.

## 1. Síria: a causa é a troca de moeda

O crédito do WDI é idêntico ao do FMI. O PIB do WDI é cerca de 100 vezes menor que o do FMI (razão mediana de 0,0100; de 0,0090 a 0,0105 nos anos da amostra).

A nota da Síria no próprio arquivo do WDI explica: em 1/1/2026, 100 libras antigas viraram 1 nova, e as contas nacionais passaram para a moeda nova. O crédito continuou na antiga.

Dividida por 100, a razão fica em 8,1% (1970), 7,5% (1990), 8,5% (2000) e 21,9% (2010), e o desvio-padrão da variável na amostra cai de 0,246 para 0,081. É conversão de unidade por fator oficial, não dado preenchido.

## 2. Os 11 saltos acima de 30 p.p. fora da Síria

| País e ano | O que o FMI mostra | Leitura |
|---|---|---|
| Coreia 2001 | Troca da série antiga pela nova: 28,5 dos 31,9 p.p. | Quebra |
| Malásia 1992 | Crédito +64% em um ano, dentro da série do FMI; BIS estável | Provável quebra |
| Nova Zelândia 1988 | Crédito +163% em um ano, dentro da série do FMI; BIS estável | Provável quebra |
| Kuwait 2015 | Crédito +8%, PIB −26% | Movimento real do PIB |
| Catar 2020 | Crédito +13%, PIB −17% | Movimento real do PIB |
| Kuwait 2020 | Crédito de 39,3 para 2,0 bilhões, também no FMI | Erro ou mudança de cobertura na origem |
| Zimbábue 2002, 2003 e 2004 | Ver seção 3 | Mistura de moedas |
| Chipre 2008 e 2018 | Crédito +28% em 2008 e −24% em 2018, iguais no FMI (série em euros) | Movimento presente na fonte |

**Abaixo de 30 p.p.,** outros casos com sinal de quebra:

- Malásia 1990 e África do Sul 2002: queda dentro da série do FMI, que o BIS não mostra.
- Hungria 1987: o crédito passa do banco central para os bancos comerciais; a soma dos dois é contínua.
- Trinidad e Tobago 2001: a troca de série explica o salto de 15,5 p.p.
- Polônia 2002 e 2004, Tajiquistão 2004: a série nova cai e volta, e a antiga não acompanha.

Malásia, Nova Zelândia, Hungria e África do Sul têm a quebra na própria série do FMI. Buscar a fonte primária não a corrige.

## 3. Zimbábue e Equador: o filtro de inflação não funciona

Nos dois, o PIB do WDI está convertido por câmbio, e o deflator deixa de medir a inflação local.

- **Equador, 1988 a 1995.** O WDI registra a moeda como dólar. O deflator fica entre −12% e 15%, com inflação ao consumidor de até 76%. São 8 observações, todas y=0, com inflação acima de 40% em `t`, `t-1` ou `t-2`.
- **Zimbábue, até 2005.** O deflator fica entre −14% e 10%. O crédito implícito é 0,40 do crédito do FMI, constante, até 1989, e depois cai com o câmbio: sinal de que o crédito não foi convertido nos primeiros anos. Isso é inferência, sem nota do WDI que confirme. Não há índice de preços no WDI nem na IFS consultada. São 15 observações, duas com y=1, e a única crise avaliável do país (1995).

Em 15 países, 192 observações da amostra não têm inflação ao consumidor em nenhuma das duas fontes (o Zimbábue responde por 15). Nelas, esse problema não pôde ser testado.

## 4. Efeito nas contagens

Observações / y=1 / crises / países com crise. Cada linha acumula a anterior, até a proposta.

| Cenário | Contagem | Só o período da seção 6 | Desvio-padrão |
|---|---|---|---|
| Caso base atual | 2875/88/48/41 | 36 em 34 | 0,246 |
| Síria corrigida (÷100) | 2875/88/48/41 | 36 em 34 | 0,081 |
| Sem Irã | 2835/88/48/41 | 36 em 34 | 0,081 |
| Sem Zimbábue até 2005 | 2820/86/47/40 | 35 em 33 | 0,079 |
| Sem Equador 1988 a 1995 | 2812/86/47/40 | 35 em 33 | 0,079 |
| Sem Kuwait 2020 e 2021 (**proposta**) | **2810/86/47/40** | 35 em 33 | 0,076 |
| Proposta, com a Síria excluída | 2767/86/47/40 | 35 em 33 | 0,076 |
| Proposta, sem as quebras da seção 2 | 2791/86/47/40 | 35 em 33 | 0,073 |

O portão da seção 4 passa em todos. As 19 observações das quebras são todas y=0. As 24 combinações de Q7 a Q9 não foram recalculadas com a proposta.

## 5. Correções depois da auditoria (2026-12-24)

- **Chipre:** a primeira versão dizia que o FMI não tinha a série depois de 2007. Estava errado: o script só procurava a unidade de moeda local, e Chipre está em euros.
- **El Salvador, até 2000:** mesmo problema de moeda do Equador, achado pelo auditor. PIB e crédito estão em dólar, embora a moeda fosse o colón. Em 1986 o câmbio de fim de ano foi de 2,5 para 5,0: o crédito sobe 24% em colones e cai 38% no Banco Mundial. Atinge `t` = 1986 (y=0) e 1987 (y=1). Decisão: `t` = 1986 e 1987 saem (D37).
- **Inflação ao consumidor acima de 40% com deflator abaixo:** além do Equador, há 13 observações em Bolívia, República Dominicana, Mongólia, Sérvia, Sudão do Sul, Síria, Venezuela e Iêmen (1994, y=1). Seguem na amostra, porque a regra da spec usa o deflator. A primeira versão as omitia.
- **Outras quebras:** Quirguistão 2007 e Jordânia 2008, todas com y=0. Entram só na robustez sem quebras (D39).
- A comparação da seção 2 usou primeiro o crédito total, e não o bancário. O auditor a refez com o indicador da spec, e as leituras se mantêm, exceto a de Chipre.
