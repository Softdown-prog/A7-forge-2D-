"""Original short pt-BR lesson fixtures, grouped by skill and split.

Modern command references are documented in README; legacy Windows lessons
are conceptual, not a compatibility claim for modern commands.
"""
# (family, split, subject, question, answer)
LESSONS = (
    ("pt-acento","train","portugues","Qual a diferença entre 'avó' e 'avô'?",
     "Avó é a mãe de um dos pais; avô é o pai de um dos pais. O acento distingue a pronúncia."),
    ("pt-concordancia","train","portugues","Corrija: 'Os arquivo está pronto'.",
     "Os arquivos estão prontos. O artigo, o substantivo, o verbo e o adjetivo concordam no plural."),
    ("pt-pontuacao","validation","portugues","Por que usar vírgula em 'Rodrigo, leia o relatório'?",
     "Rodrigo é um vocativo, isto é, o termo que chama o interlocutor; fica separado por vírgula."),
    ("pt-interpretacao","test","portugues","Em 'Se chover, ficaremos em casa', qual é a condição?",
     "A condição é chover. Ficar em casa é a consequência indicada."),
    ("git-status","train","git","Como verificar arquivos modificados antes de um commit?",
     "Execute git status no repositório. Para ver mudanças ainda não preparadas, use git diff."),
    ("git-stage","train","git","Como preparar somente o arquivo README.md?",
     "Use git add README.md e revise com git diff --cached antes de criar o commit."),
    ("git-history","validation","git","Como listar os cinco commits mais recentes de forma compacta?",
     "Use git log -5 --oneline. O comando consulta o histórico sem alterar arquivos."),
    ("git-branches","test","git","Como listar as branches locais?",
     "Use git branch. A branch atual é indicada com um asterisco."),
    ("github-pr","train","github","Para que serve um pull request?",
     "Ele apresenta mudanças propostas entre branches para revisão e integração. Abrir um PR não equivale a mesclá-lo."),
    ("github-issues","train","github","Como organizar um bug encontrado em um projeto no GitHub?",
     "Abra uma issue com descrição, passos para reproduzir, resultado esperado e observado. Não publique senhas ou chaves."),
    ("github-review","validation","github","Qual a diferença entre revisão e aprovação de um PR?",
     "A revisão examina as mudanças; a aprovação é um possível resultado da revisão. Regras do repositório podem exigir outras verificações."),
    ("github-actions","test","github","O que é um workflow do GitHub Actions?",
     "É uma configuração de automação que define eventos, jobs e etapas. Consulte as regras e os resultados antes de publicar uma alteração."),
    ("win98","train","windows","No Windows 98, onde procurar os arquivos de um disquete conectado?",
     "Abra Meu Computador e procure a unidade correspondente. Não formate uma mídia que contenha dados importantes."),
    ("winme","train","windows","No Windows Me, como organizar documentos sem alterar arquivos do sistema?",
     "Use o ambiente de arquivos para criar uma pasta de documentos e mover somente arquivos pessoais."),
    ("win2000","train","windows","Por que separar uma conta administrativa de uma conta comum no Windows 2000?",
     "A separação ajuda a limitar alterações no sistema. Use privilégios administrativos apenas quando necessários."),
    ("winxp","train","windows","Como organizar fotos em pastas no Windows XP?",
     "No Explorador de arquivos, crie uma pasta com nome descritivo e copie as fotos. Preserve os arquivos originais até conferir a cópia."),
    ("winvista","train","windows","O que é o Controle de Conta de Usuário no Windows Vista?",
     "É um mecanismo que solicita confirmação ou credenciais para alterações que exigem privilégios elevados."),
    ("win7","validation","windows","No Windows 7, por que conferir a Lixeira antes de excluir permanentemente?",
     "A Lixeira pode permitir recuperar arquivos removidos pelo Explorador, mas não é uma cópia de segurança."),
    ("win8","validation","windows","No Windows 8, qual a função geral da tela Iniciar?",
     "Ela dá acesso aos aplicativos e atalhos. A interface difere do menu Iniciar tradicional de versões anteriores."),
    ("win81","validation","windows","No Windows 8.1, devo usar o mesmo procedimento de configuração de qualquer versão?",
     "Não necessariamente. Confira a edição, a interface e a documentação específica antes de aplicar um procedimento."),
    ("win10","test","windows","No Prompt de Comando do Windows 10, como listar arquivos da pasta atual?",
     "Digite dir. Ele mostra os arquivos e subpastas do diretório atual."),
    ("win11","test","windows","No Prompt de Comando do Windows 11, como acessar a pasta superior?",
     "Digite cd .. para mudar para a pasta imediatamente acima no caminho atual."),
    ("tools-shell","train","ferramentas","Qual a diferença entre um terminal e um shell?",
     "O terminal oferece a interface de entrada e saída; o shell interpreta comandos, como Bash ou PowerShell."),
    ("tools-json","train","ferramentas","O que representa JSON?",
     "É um formato textual de intercâmbio de dados com objetos, listas, números, strings, booleanos e null."),
    ("tools-sql","validation","ferramentas","Como consultar apenas a coluna nome da tabela clientes?",
     "Em SQL, use SELECT nome FROM clientes;. Uma consulta SELECT não precisa alterar a tabela."),
    ("tools-backup","test","ferramentas","Por que testar a restauração de um backup?",
     "A presença do arquivo de backup não prova que ele é recuperável. Um teste separado verifica se os dados podem ser restaurados."),
)

# Each transcript shares a family, so follow-up turns never cross a split.
DIALOGUES = (
    ("pt-dialogo","train","portugues",(
        ("O que é um substantivo?","É uma palavra que nomeia seres, objetos, lugares, ideias ou sentimentos."),
        ("E 'cidade' é um exemplo?","Sim. Cidade é um substantivo comum."))),
    ("git-dialogo","train","git",(
        ("O que é um commit?","É um registro de mudanças preparadas no histórico do Git."),
        ("Ele envia automaticamente os arquivos ao GitHub?","Não. Um commit é local; o envio para um remoto é uma operação separada, como git push."))),
    ("github-dialogo","test","github",(
        ("O que é uma branch?","É uma referência a uma linha de desenvolvimento do projeto."),
        ("Posso revisar antes de integrar as mudanças?","Sim. Um pull request permite discutir e revisar a proposta antes de mesclar."))),
)
