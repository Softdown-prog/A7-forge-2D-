"""Hand-authored PT-BR training and evaluation families for the NPC pilot."""

EXTRA_TRAIN = {
    "inspect": (
        "mostra a ficha", "olha os arquivos", "confere a receita", "abra a ficha",
        "verifique a receita", "exibir o modelo", "quero ver os arquivos",
        "me mostre o modelo", "consulta a ficha", "inspecione o modelo",
        "checar a receita", "checa a ficha", "ver os dados", "olhar o modelo",
        "abrir a receita", "exibe os dados", "confira o modelo", "mostrar os dados",
    ),
    "prepare": (
        "prepara o pedido", "monta a solicitação", "gere a prancha", "crie um pedido",
        "montar o rascunho", "gera um job", "prepare uma solicitação",
        "faz um pedido", "fazer um rascunho", "faça uma prancha", "monte um job",
        "cria uma solicitação", "quero preparar o pedido", "gerar a spritesheet",
        "montar uma spritesheet", "preparar uma folha", "montar a folha",
        "gerar uma solicitação de caminhada",
    ),
    "abstain": (
        "não mostrar a ficha", "não criar solicitação", "nunca montar pedido",
        "parar o job", "cancelar o rascunho", "publicar a prancha",
        "quero executar o job", "renderizar a folha", "rodar o pedido",
        "editar a ficha", "trocar o modelo", "apagar a receita",
        "enviar a solicitação", "salvar os arquivos", "desfazer o pedido",
        "iniciar a renderização", "remover a spritesheet", "modificar os dados",
    ),
}

# Frozen separately from the first 12 examples. No generated paraphrases.
CHALLENGE = {
    "informal": {
        "inspect": ("me mostra a ficha", "confere os dados pra mim", "olha a receita",
                    "me exibe o modelo", "checa os arquivos", "consulta o modelo"),
        "prepare": ("monta uma prancha pra mim", "faz um rascunho", "prepara um job",
                    "gera a folha", "cria o pedido", "monta uma spritesheet pra mim"),
    },
    "polite": {
        "inspect": ("por favor, mostre a receita", "poderia verificar os arquivos?",
                    "pode exibir a ficha?", "quero consultar os dados",
                    "confira a ficha, por favor", "gostaria de ver a receita"),
        "prepare": ("poderia gerar um rascunho?", "por favor, monte a prancha",
                    "quero criar um job", "pode fazer uma solicitação?",
                    "gostaria de montar o pedido", "prepare a folha, por favor"),
    },
    "negation": {
        "abstain": ("nem pense em preparar pedido", "não quero ver ficha",
                    "sem montar prancha", "não faça uma solicitação", "deixe de criar pedido",
                    "jamais preparar o job"),
    },
    "ambiguous": {
        "abstain": ("ver ficha e montar job", "mostrar ficha receita", "pedido preparar",
                    "preparar pedido ou prancha", "conferir ficha modelo", "preparar pedido pedido"),
    },
    "unsupported": {
        "abstain": ("subir prancha no jogo", "preparar pedido 2", "gerar prancha 8x8",
                    "preparar pedido /", "criar pedido para outro personagem", "montar job; publicar"),
    },
    "incomplete": {
        "abstain": ("", "por favor", "pode preparar?", "um pedido", "ver", "ficha do personagem"),
    },
}

# Separate post-development probe. Includes expressions beyond the grammar.
PROBE = {
    "new_phrasing": {
        "inspect": ("consegue me mostrar a ficha?", "dá uma olhada na receita",
                    "pode me mostrar os dados do personagem?", "olha o modelo pra mim",
                    "abre os arquivos", "só verificar a receita, por favor"),
        "prepare": ("deixa o pedido pronto", "quero que monte um job",
                    "faz uma prancha de caminhada para revisão", "pode me preparar um pedido?",
                    "monte uma spritesheet de caminhada", "rascunhe a solicitação"),
    },
    "new_boundaries": {
        "abstain": ("ver a ficha e depois gerar a folha", "olha o pedido",
                    "gere um job e rode", "se der tempo prepara o pedido",
                    "monta duas pranchas", "não precisa checar a ficha",
                    "crie um pedido #3", "gerar a prancha em oito direções",
                    "faz uma folha e manda", "mostrar os dados de outro NPC",
                    "posso apagar o pedido?", "sem consultar a receita"),
    },
}

# Third cycle. Frozen before fitting the candidate, never used by training.
TRANSFER = {
    "paraphrases": {
        "inspect": ("me deixa conferir o modelo", "mostre os dados pra mim",
                    "quero olhar a ficha", "verifique os arquivos por favor",
                    "dá pra abrir a ficha?", "pode consultar a receita do personagem?"),
        "prepare": ("faça um job pra mim", "monte uma folha de caminhada",
                    "quero gerar o pedido para revisão", "dá pra criar uma prancha?",
                    "me ajuda a montar o rascunho", "poderia preparar a spritesheet?"),
    },
    "restrictions": {
        "abstain": ("não verificar o modelo", "não monte nenhuma folha",
                    "prepare o pedido e envie por email", "ver dados e criar job",
                    "montar o job 17", "exibir a receita do inimigo",
                    "mostrar o arquivo secreto", "fazer o pedido amanhã",
                    "gerar folha ou consultar dados", "criar job sem revisão",
                    "preparar a ficha", "ver uma solicitação"),
    },
}
