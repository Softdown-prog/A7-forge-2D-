# Referências de magia de área e projéteis

Três pranchas originais do proprietário, 1536×864 e 32 quadros cada
(6 idle, 8 walk, 8 attack, 4 get_hit, 6 death). Fontes WEBP preservadas
byte a byte; SHA256, silhuetas/paletas 24×24, máscaras 64×64 e componentes.
Máscaras de primeiro plano, não rótulos semânticos aprovados.

| Pasta | Ataque observado | Quadros tocando margem interna |
| --- | --- | --- |
| wizard_fire_area | impacto, anel de fogo no chão e dissipação | 11 |
| wizard_green | projétil direcional verde | 7 |
| wizard_gold | projétil direcional dourado | 7 |

Índices zero-based. A referência de área tem preparação (0–1), impacto
no chão (2), expansão/manutenção de fogo (3–5), dissipação (6–7).
Verde/dourado: preparação (0–2), disparo (3–5), retorno (6–7).
Na morte, chapéu solto e cinzas; não inferir anatomia oculta.
Variantes correlacionadas: manter a família de magos agrupada em
futura divisão de treino/validação, não contar como independentes.
Cor não determina classe de magia. A alteração conjunta das cores
da roupa e do efeito não identifica automaticamente seus slots.
O algoritmo atual é procedural, não uma rede neural.

Próximo passo: separar corpo, roupa, equipamentos e VFX com geometria,
posição, continuidade e revisão humana. Excluir ataque/dano/morte
de fitting estático; até idle contém chama. VFX de área terá atlas
separado e âncora no chão, projétil trajetória independente.
Margem tocada é alerta de possível recorte, não prova de truncamento.
Não ampliar células sobre quadros vizinhos. Não inferir timing,
dano ou vistas ocultas. Sem mudanças nas receitas V3, rig ou Terrania.
Teste reproduz extração e verifica checksums e alertas.
Relacionado à issue #164 e PR #189.
