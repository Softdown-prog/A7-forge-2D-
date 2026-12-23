# SoftVideo Engine · edição audiovisual para agentes e demonstrações dos jogos

[Índice](README.md) · [Diário do Dot](diario-dot.md) · [Ferramentas de jogos](15-oficinas.md)

**Pesquisa e direção: Softdown.** Este capítulo documenta a produção audiovisual relacionada à apresentação e revisão dos jogos. Datas em Brasília (UTC−3). As referências de Git registram código e documentação da época; os resultados numéricos são relatos de testes contemporâneos recuperados das conversas, não testes reexecutados nesta revisão.

## A ideia de 4 de dezembro de 2026

Na sessão de ChatGPT sobre criação de motor de edição de vídeo, às 22h47–22h49, a proposta separava edição manual (CapCut) de um serviço para agentes: API sem editor gráfico complexo, Go e FFmpeg, captura de aplicações e jogos, seleção e edição de cenas, transições, trilha, textos, exportação e avaliação por miniaturas e prévias. A aplicação prática era automatizar demonstrações e material de revisão sem exigir que o desenvolvedor repetisse uma edição manual.

O [primeiro registro de visão, 1380818](https://github.com/Softdown-prog/SoftVideo-Engine/commit/13808181910dc6dcfafa3fa6bbc82c1ad5ff8ecb), e a [fundação JSON/REST, e4dcf50](https://github.com/Softdown-prog/SoftVideo-Engine/commit/e4dcf500071253dc960114e36b156e33152f355b), são de 04/12. O [repositório SoftVideo Engine](https://github.com/Softdown-prog/SoftVideo-Engine) é um projeto independente.

## Marcos versionados

| Data | Fonte | Resultado registrado |
|---|---|---|
| 04/12 23h47 | [1380818](https://github.com/Softdown-prog/SoftVideo-Engine/commit/13808181910dc6dcfafa3fa6bbc82c1ad5ff8ecb) | Documento de visão do motor audiovisual. |
| 04/12 23h48 | [e4dcf50](https://github.com/Softdown-prog/SoftVideo-Engine/commit/e4dcf500071253dc960114e36b156e33152f355b) | Contrato de timeline e validação REST. |
| 05/12 10h41 | [278c059](https://github.com/Softdown-prog/SoftVideo-Engine/commit/278c059a7093c41e25f35ef09505ca339c3c3e6e) | Integração da fundação headless. |
| 05/12 13h34 | [4f78f0d](https://github.com/Softdown-prog/SoftVideo-Engine/commit/4f78f0d91ef809ce772f00ee8aa6f24017ab7689) | Ponte MCP local com ferramentas tipadas de renderização. |
| 05/12 13h43 | [545cc74](https://github.com/Softdown-prog/SoftVideo-Engine/commit/545cc7439ae2996ed0d29debb4de27f2a8c88ec7) | Revisão visual e verificações de qualidade pelo MCP. |
| 05/12 14h00 | [cd5315a](https://github.com/Softdown-prog/SoftVideo-Engine/commit/cd5315a84098464d6bb40fc781a9f606ce24737a) | API autenticada e ponte HTTPS configurável. |
| 05/12 14h03 | [a909c68](https://github.com/Softdown-prog/SoftVideo-Engine/commit/a909c682e82d0ed439afc3f3bcbf79675c9b3b5d) | Teste integrado com uma renderização real. |
| 05/12 14h33 | [796181d](https://github.com/Softdown-prog/SoftVideo-Engine/commit/796181d57b6de9ab56721d30b6c87e38bd5aa463) | Captura de jogos Playwright com cenários tipados. |
| 05/12 14h41 | [cb51204](https://github.com/Softdown-prog/SoftVideo-Engine/commit/cb51204ca77e13e76e5bf6a521368172102fe31f) | Liga captura à importação de mídia e fila de render. |
| 05/12 14h49 | [4052e84](https://github.com/Softdown-prog/SoftVideo-Engine/commit/4052e846e611e5bb49b9767586811588be6b2ec9) | Captura experimental sequencial com relógio virtual. |
| 05/12 14h55 | [f8deff9](https://github.com/Softdown-prog/SoftVideo-Engine/commit/f8deff9adb9190887ea40f8b97eacf7ec711a1fd) | Preparação Docker separada dos componentes de captura e edição. |
| 05/12 15h37 | [6031f27](https://github.com/Softdown-prog/SoftVideo-Engine/commit/6031f279496e8a9d9a814125af509df97b6d645e) | Presets de imagem por REST e MCP. |
| 05/12 15h45 | [7c7a18c](https://github.com/Softdown-prog/SoftVideo-Engine/commit/7c7a18cc5d05527ec4c062eb45b1bdad2997bd3c) | Métricas de imagem amostradas para revisão comparativa. |
| 05/12 16h14 | [bbd7222](https://github.com/Softdown-prog/SoftVideo-Engine/commit/bbd7222d80e50a1b7fb3a710f7a797f2bc89586a) | Atualização privada condicionada a CI e ausência de jobs ativos. |

## Módulos e responsabilidades

- **Captura:** Playwright/Chromium e cenários reproduzíveis; relógio virtual experimental. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/CAPTURE_PIPELINE.md).
- **Ingestão:** identificação de mídias, FFprobe, persistência, validação de entradas. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/MEDIA.md).
- **Edição:** receita de timeline, cortes, sobreposições, cores, nitidez, reenquadramento, legendas, zoom e tempo de clipes. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/ADVANCED_EDITING.md).
- **Composição e áudio:** transições, som original, trilha, volume, equalização, normalização e efeitos. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/AUDIO_BATCH.md).
- **Renderização:** FFmpeg, MP4 H.264, presets e fila persistente independente. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/RENDER.md).
- **Revisão:** miniaturas/contato visual, qualidade, quadros congelados, silêncios e telas pretas. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/QUALITY.md).
- **Agentes:** catálogo de recursos, ferramentas MCP, REST, retorno de imagens e relatório. [Guia](https://github.com/Softdown-prog/SoftVideo-Engine/blob/main/docs/AGENT_TOOLS.md).

O padrão separa **intenção → receita → execução → resultado → revisão**, como nos outros pipelines do caderno; aqui o backend é FFmpeg e a saída é audiovisual. Não é um modelo de aprendizado de vídeo próprio.

## Demonstrações recuperadas

| Data | Vídeo ou teste | Resultado relatado |
|---|---|---|
| 05/12 | Terrania — Demonstração de efeitos | Captura real do jogo editada com o próprio SoftVideo: MP4 14,4 s, 720 × 1280, 30 fps, moldura neon, transições, zoom, legendas e trilha. |
| 05/12 | Benchmark do mesmo vídeo | 432 quadros em ambos os perfis; padrão 13,77 s de render, pico de 419 MiB, arquivo 959 KiB; alta qualidade 19,61 s, 495 MiB e 1,89 MiB. Sincronismo relatado aprovado nos dois. |
| 05/12 | SoftVideo — Motion Lab | Quatro cenas inéditas, 18,8 s, 720 × 1280, 564 quadros a 30 fps; cenas de origem 60 fps. A análise relatou zero quadros duplicados ou congelamentos e intervalos de 33,33 ms. |
| 06/12 | Terrania — Litoral e Gelo | Cinco cenas reais de caranguejo e Gigante de Gelo, moldura, legendas animadas e trilha. 30,4 s em 720 × 1280, render 26,64 s relatado. |
| 12/12 | **Do protótipo ao jogo** | Vídeo de 38 s, vertical, editado no SoftVideo e entregue pelo Dot. Golem no Estúdio 2D, pirata no CH Blender, cenas reais do Terrania e Motion Lab; trilha original e textos em português. O autor relata ter preservado o vídeo. |
| 20–21/12 | Softload · editor e exportação de templates | Outros vídeos verticais com captura real do editor; mostram seleção de tema, modelos, prévia e exportação XML. São provas de uso do SoftVideo fora de jogos, não medição de eficiência do Blender. |

Os arquivos dos vídeos foram entregues nas sessões originais; o documento não republica os arquivos privados. As medições de desempenho são de seus respectivos ambientes, sem extrapolação automática para outros computadores. Não confundir capacidade descrita no README com qualidade homologada de todos os módulos ou com implantação contínua sem falhas.
