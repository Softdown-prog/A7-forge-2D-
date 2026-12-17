"""Lições originais de criptografia defensiva em português brasileiro.

Referências primárias para revisão:
* SHA-256: FIPS 180-4, https://doi.org/10.6028/NIST.FIPS.180-4
* HMAC-SHA-256: vetores públicos do RFC 4231, https://www.rfc-editor.org/rfc/rfc4231
* Assinaturas digitais: FIPS 186-5, https://doi.org/10.6028/NIST.FIPS.186-5
* AEAD e nonces: RFC 5116, https://www.rfc-editor.org/rfc/rfc5116
* Gestão de material criptográfico: NIST SP 800-57 Parte 1 Rev. 5,
  https://doi.org/10.6028/NIST.SP.800-57pt1r5

Somente bytes fixos de laboratório; nenhuma chave de produção, rede,
dependência externa ou implementação própria de primitivas.
"""

SUBJECT = "criptografia"

SHA256_CASES = (
    (b"", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    (b"abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
)

# RFC 4231, seção 4.2: chave e mensagem são um vetor público, nunca credenciais.
RFC4231_CASE1 = (
    bytes.fromhex("0b" * 20), b"Hi There",
    "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7",
)

LESSONS = (
    ("crypto-sha256-bytes", "train", SUBJECT,
     "Qual é o SHA-256 dos três bytes ASCII abc, sem quebra de linha?",
     "É " + SHA256_CASES[1][1] + ". O resumo é calculado sobre bytes; uma quebra de linha acrescenta outro byte."),
    ("crypto-hmac-purpose", "train", SUBJECT,
     "Dois serviços controlados pela mesma equipe compartilham uma chave. Para verificar integridade e autenticidade de uma mensagem, uso SHA-256 sozinho ou HMAC-SHA-256?",
     "Use HMAC-SHA-256 por meio de uma biblioteca. O MAC usa a chave compartilhada; um hash sem chave não autentica quem enviou. HMAC não cifra a mensagem."),
    ("crypto-key-separation", "train", SUBJECT,
     "Devo usar a mesma chave de produção para todos os ambientes e finalidades?",
     "Não. Separe chaves de produção e testes e separe finalidades conforme o protocolo. Restrinja quem pode acessar cada chave e documente rotação e revogação."),

    ("crypto-hmac-rfc", "validation", SUBJECT,
     "No caso 1 do RFC 4231, a chave pública do teste tem vinte bytes 0b e a mensagem é Hi There em ASCII. Qual a tag completa HMAC-SHA-256?",
     "A tag do vetor de teste é " + RFC4231_CASE1[2] + ". Use esses bytes apenas para verificar a implementação."),
    ("crypto-signature-verification", "validation", SUBJECT,
     "Tenho uma assinatura destacada de um pacote e uma chave pública recebida junto com o arquivo. Uma assinatura matematicamente válida basta?",
     "Não. Verifique a assinatura sobre os bytes esperados com uma chave pública obtida de fonte confiável, confirme a identidade e verifique a política de confiança. A assinatura não torna o conteúdo confidencial."),
    ("crypto-aead-associated-data", "validation", SUBJECT,
     "Num esquema AEAD, o identificador público do formato do arquivo pode ser autenticado sem ser cifrado?",
     "Sim. Ele pode entrar como dado associado, que é autenticado mas continua visível. A verificação deve usar os mesmos dados associados da cifragem."),

    ("crypto-digest-provenance", "test", SUBJECT,
     "Baixei um arquivo e um SHA-256 da mesma página sem uma referência confiável. A coincidência do resumo prova que o arquivo veio do publicador legítimo?",
     "Não. Ela só prova que os bytes correspondem ao resumo apresentado. Valide a origem do resumo por um canal confiável ou verifique uma assinatura vinculada ao publicador."),
    ("crypto-aead-failure", "test", SUBJECT,
     "Ao abrir um backup cifrado, a biblioteca informa falha de autenticação. Posso importar o texto parcial para tentar recuperar o que der?",
     "Não. Trate o resultado como não confiável, não use texto parcial e investigue a origem do erro sem revelar chaves. Preserve o backup original."),
    ("crypto-mac-verify", "test", SUBJECT,
     "Com uma tag HMAC binária de tamanho fixo já decodificada, como devo conferir se os bytes são os esperados em Python?",
     "Recalcule o HMAC com a chave autorizada e os bytes exatos e use hmac.compare_digest entre valores de mesmo tipo e tamanho esperado. Rejeite formatos inválidos e não registre a chave."),
)

DIALOGUES = (
    ("crypto-file-representation-dialogue", "train", SUBJECT, [
        ("Posso converter um arquivo para texto antes de conferir seu SHA-256?",
         "Para conferir o resumo publicado de um arquivo, leia os bytes originais. Decodificar e salvar novamente pode mudar codificação ou quebras de linha."),
        ("E para um arquivo grande, preciso carregar tudo na RAM?",
         "Não. Leia blocos binários e atualize hashlib.sha256 na ordem original. Use hexdigest ao final para obter a representação hexadecimal."),
    ]),
    ("crypto-key-incident-dialogue", "validation", SUBJECT, [
        ("Uma chave de assinatura apareceu num log compartilhado. Apagar a linha resolve?",
         "Não conte com a exclusão do log. Trate a chave como potencialmente exposta, restrinja o acesso ao incidente, revogue quando aplicável e siga o plano de rotação."),
        ("Como sei quais aplicações precisam da nova chave?",
         "Consulte o inventário de chaves e serviços consumidores, verifique versões ou identificadores e atualize apenas as integrações afetadas. Não compartilhe o valor da chave."),
    ]),
    ("crypto-nonce-management-dialogue", "test", SUBJECT, [
        ("Vou reiniciar um exportador AES-GCM que usa contador para nonces. Posso zerar o contador sem mudar a chave?",
         "Não. AES-GCM não pode repetir o nonce com a mesma chave. Use um mecanismo confiável que preserve a unicidade após reinícios ou faça rotação de chave conforme o protocolo."),
        ("O nonce precisa ficar secreto junto com a chave?",
         "Não. Pode acompanhar o texto cifrado conforme o formato. A chave é secreta; o nonce deve seguir as regras do esquema, incluindo unicidade por chave nesse exemplo."),
    ]),
)
