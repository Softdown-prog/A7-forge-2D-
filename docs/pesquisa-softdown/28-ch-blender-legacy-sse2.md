# 28 — CH Blender Legacy: adaptação de SSE4.2 a x86-64/SSE2

**Levantamento de 23/12/2026. Período técnico: 03–06/10/2026.** Complemento do [histórico local do Codex](26-codex-historico-local.md). Releitura direcionada dos 27 turnos da sessão técnica C05, com oito commits originais do CH Blender, cinco documentos/arquivos versionados e uma execução histórica externa de CI conferidos. Não houve nova compilação, teste ou alteração do Blender nesta coleta.

## 1. O problema e a decisão técnica

Em 03/10/2026, às 13:17:10 BRT (16:17:10 UTC), a instrução inicial do responsável pelo projeto exigia a versão **Blender 4.2.3 LTS Windows x64 portátil**, sem downgrade. Às 13:34:28 BRT, o Codex registrou o ZIP completo e conferido, mas o executável oficial retornou -1 sem saída em `--version`. A tentativa inicial não passou.

Às **14:01:30 BRT (17:01:30 UTC)**, foi enviada ao Codex uma especificação técnica de 20 etapas para criar o **CH Blender Engine 4.2.3 Legacy CPU**. O registro documenta a orientação do responsável, que encaminhou a especificação ao agente de programação; não atribui ao responsável sozinho cada linha de código gerada com assistência.

A especificação tinha decisões concretas:

- manter a versão, a API bpy e os contratos existentes do CH Blender, não instalar Blender 3.6 como atalho;
- detectar a CPU via CPUID; distinguir SSE4a de SSE4.1/SSE4.2 e AVX; usar o baseline x64/SSE2;
- investigar o código de inicialização e o kernel do Cycles, e não apenas retirar a mensagem de CPU não suportada;
- desativar SIMD automático e dependências incompatíveis; recompilar as dependências de fonte; auditar flags e binários;
- manter mesh, modificadores usados, materiais, câmera ortográfica, render Cycles CPU, RGBA, importação/exportação necessária e execução sem interface;
- testar Embree SSE2 em uma segunda variante e escolher conforme resultado; exigir uma receita real com quatro vistas;
- separar os patches do fonte upstream e automatizar o build, o manifesto, a verificação e a seleção do backend.

O código-base externo foi fixado na tag v4.2.3, commit `0e22e4fcea037eeec1531fdbfc32d3acb88b4bd5` do projeto Blender. A contribuição documentada é a adaptação Legacy e sua integração ao CH Blender, não a criação do Blender upstream.

## 2. Alterações no fonte e integração

| Componente | O que efetivamente mudou |
|---|---|
| [CPU probe](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/cpu_probe.cpp) | Consulta CPUID e registra cada capacidade da máquina. |
| [legacy.cmake](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/legacy.cmake) | MSVC x64 com baseline SSE2; /Od /Ob0 /Oi-; WITH_CPU_CHECK, WITH_CPU_SIMD e WITH_CYCLES_NATIVE_ONLY OFF; headless, Cycles CPU, Python, OpenColorIO, OpenEXR, TBB e compositor CPU mantidos. |
| [Patch 0001](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/patches/0001-cycles-scalar-legacy.patch) | Em intern/cycles/util/optimization.h, condiciona a definição automática de __KERNEL_SSE42__ à ausência de CH_BLENDER_LEGACY_CPU. |
| [Patch 0006](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/patches/0006-cycles-scalar-entry-and-capabilities.patch) | Em kernel/device/cpu/kernel.cpp, não ativa o kernel SSE/SSSE3/SSE4.2 automaticamente na variante Legacy. Em device/cpu/device.cpp, protege o acesso à string de capacidades vazia. |
| [Patch 0013](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/patches/0013-opencolorio-exclude-disabled-isa.patch) | Exclui unidades AVX/AVX2 do OpenColorIO quando desabilitadas; evita flags /arch modernas acidentais. |
| [Patch 0015](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/patches/0015-native-boost-setup-and-sse2.patch) | Ajusta o ambiente MSVC nativo e Boost Atomic SSE2, sem selecionar SSE4.1. |
| [Patches 0017/0018](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/PATCHES.md) | Instalação Windows condicionada a recursos habilitados; evita copiar bibliotecas opcionais desativadas. |
| [backend.py](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/backend.py) | Marcador identifica official_4_2_3 ou legacy_cpu_4_2_3, sem mudar a versão nem os contratos. O denoising é desligado somente no Legacy. |
| [real_recipe_test.py](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/real_recipe_test.py) | Testa o worker real e valida 12 PNGs (cor/sombra/máscara em quatro direções), câmera, iluminação, materiais, footprint e anchor. |

Foram registrados **18 patches em 22 arquivos upstream**. A reprodução registra hashes e recusa alterações não versionadas. As dependências críticas incluem Python 3.11.7, NumPy 1.24.3 sem dispatch elevado, OpenSSL 3.1.5 sem ASM, OpenImageIO 2.5.11.0 SSE2, OpenColorIO 2.3.2 SSE2, TBB, Boost, OpenEXR, Imath e OpenSubdiv. A lista precisa está em [dependencies.json](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/dependencies.json).

A adaptação não foi simplesmente editar um requisito no menu: envolve código C/C++ do Cycles, dependências, CMake, instalação, API de execução, renderização e preflight. As decisões originais permanecem reproduzíveis no Git.

## 3. Cronologia dos commits

Horário BRT = UTC−3; horário de autoria disponibilizado pelo GitHub, não necessariamente o momento de integração pública.

| BRT | UTC | Commit original | Alteração |
|---|---|---|---|
| 2026-10-03 16:42:06 | 2026-10-03 19:42:06 | [fbed0d4](https://github.com/Softdown-prog/Ch_blender/commit/fbed0d403257c3c3a22d9e730debf7e6aa834e2f) | Add reproducible Blender 4.2.3 legacy CPU build and backend |
| 2026-10-03 17:35:53 | 2026-10-03 20:35:53 | [362eff1](https://github.com/Softdown-prog/Ch_blender/commit/362eff133f2f3ae87b14a8494a4ea669b163c5b1) | Fix native packaging and remove disabled OpenColorIO ISA units |
| 2026-10-03 17:54:48 | 2026-10-03 20:54:48 | [cec2230](https://github.com/Softdown-prog/Ch_blender/commit/cec2230bea36107c43dbe4f1bf9505e11bb0579d) | Configure native Boost toolchain and retain SSE2 atomic backend |
| 2026-10-03 18:41:05 | 2026-10-03 21:41:05 | [91aeac2](https://github.com/Softdown-prog/Ch_blender/commit/91aeac263891fb800349a6577a02e7dbeb0d29eb) | Fix Windows build paths and Cycles chrono compatibility |
| 2026-10-03 20:27:09 | 2026-10-03 23:27:09 | [ee761eb](https://github.com/Softdown-prog/Ch_blender/commit/ee761ebd6e867570273b96f619013721d3e8f2d4) | Validate Blender 4.2.3 Legacy on Phenom and preserve headless masks |
| 2026-10-03 20:27:09 | 2026-10-03 23:27:09 | [bc17a8b](https://github.com/Softdown-prog/Ch_blender/commit/bc17a8bbe1b366a389e10e623b329f6de4728860) | Resolve validated Legacy Blender before official Windows backend |
| 2026-10-03 20:50:20 | 2026-10-03 23:50:20 | [2994ba2](https://github.com/Softdown-prog/Ch_blender/commit/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76) | Keep Legacy production approval gated on official comparison |
| 2026-10-03 20:58:36 | 2026-10-03 23:58:36 | [1f7536d](https://github.com/Softdown-prog/Ch_blender/commit/1f7536d9b3c1450276edced61dab7a719773fa0d) | Merge branch 'ch-blender-423-legacy-cpu' |

A sessão registra que às 20:27:33 BRT de 03/10 (23:27:33 UTC) o agente reportou a build validada após os gates. Às 20:29:42 BRT, o responsável solicitou publicar os commits na branch de revisão. Às 20:49:29 BRT, solicitou separar a validação do pipeline da aprovação de produção; `2994ba2` implementa essa distinção. Às 20:58:06 BRT, autorizou a integração em main. O merge `1f7536d` foi verificado.

## 4. Resultados técnicos históricos

[REPORT.md](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/REPORT.md) · [local-validation.json](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/local-validation.json) · [ISA_REVIEW.md](https://github.com/Softdown-prog/Ch_blender/blob/2994ba2d1dde193b3c1f7e5b272d7569d63e9b76/tools/ch_blender/legacy_cpu/ISA_REVIEW.md)

| Gate | Registro |
|---|---|
| CPU | AMD Phenom II X6 1055T; SSE, SSE2, SSE3, SSE4a; sem SSSE3, SSE4.1, SSE4.2, AVX, AVX2 ou F16C. |
| Inicialização | Blender 4.2.3 LTS, exit 0; bpy e background aprovados. |
| Render | Cycles CPU 64×64 PNG RGBA; textura, BEVEL/SUBSURF; round-trip .blend/FBX/GLB/OpenEXR. |
| Worker CH | 12 PNGs RGBA, 4 direções, câmera/âncora/luzes/materiais/footprint validados. |
| ISA | 6.243 comandos de compilação sem flags elevadas; 159 binários revistos com hash, fonte e símbolos. |
| Testes | 32 testes selecionados passaram; inventário completo tinha 15 entradas ausentes preexistentes. |
| Embree | 12 PNGs idênticos byte a byte entre as duas variantes Legacy. Sem Embree: 17,70 s; com Embree SSE2: 19,53 s. Escolhido sem Embree (aprox. 10,4% mais lento com Embree). |
| SHA-256 registrado do executável | `312bf1f30c634222c4d5bd19762d47918705756f4a127df630811624d75b389a` |

A análise ISA não significa ausência universal de instruções modernas em todos os caminhos; o relatório distingue dispatch protegido por CPUID de requisitos obrigatórios. `pipelineValidated=true`, `productionValidated=false`; não havia PNG oficial comparável para homologação artística. Os resultados acima são os registros históricos versionados, não testes repetidos em dezembro.

## 5. Continuidade do trabalho

- 03/10 às 22:29:29 BRT (04/10 01:29:29 UTC): pedido de revisão do pool. Registro do Codex confirma 21 testes, 350 jobs (335 válidos/15 inválidos) e um render real de quatro vistas. Reproduziu timeout que deixava processo filho, colisão de caminhos e lacunas de relatórios.
- 04/10, 06:12:39 BRT (09:12:39 UTC): síntese técnica da automação do CH Blender, receitas, preflight, máscaras, câmera, animação, cache e revisões. Às 07:08:46 BRT esclareceu-se que mudanças nos scripts Python não exigiam recompilar o executável, mas mudanças no núcleo C/C++, dependências ou flags exigiam.
- 06/10, 15:44:45–15:47:48 BRT (18:44:45–18:47:48 UTC): configurada e relatada a integração do backend local no City Horizon; [execução 37513825974](https://github.com/Softdown-prog/City-horizon-/actions/runs/37513825974) conferida novamente na API do GitHub: job smoke concluído com sucesso, etapa de render Cycles CPU e upload de evidência aprovados. [Commit do workflow 9a5d79f](https://github.com/Softdown-prog/City-horizon-/commit/9a5d79f).

## 6. Relevância para o acervo

O acervo documenta passagem de uma limitação real de hardware a uma variante funcional, regressões, critérios de aceitação, revisão de binários e integração a um pipeline de produção de assets. É um registro específico de desenvolvimento e de decisões técnicas da Softdown com assistência do Codex. A relação com qualquer implementação externa deve ser analisada separadamente com seus próprios registros; não se deduz acesso a partir dos commits da Softdown. Os originais de conversa continuam privados; o presente capítulo publica síntese técnica e links de arquivos já versionados.
