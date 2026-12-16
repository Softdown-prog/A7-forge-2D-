"""A7 original static diagnostic questions; never consumed by curriculum or training.

Answers are deliberately constrained to short strings for deterministic grading.
This public suite is a regression canary, not a secret exam or fluency measure.
"""

# Two distinct questions per curriculum subject. No templates from curriculum.
SUBJECT_QUESTIONS = {
    "portugues": [
        ("Qual é o plural de cidadão? Responda só a palavra.", "cidadãos"),
        ("Complete com a forma correta de haver: Ontem ___ problemas. Só a palavra.", "houve"),
    ],
    "matematica": [
        ("Calcule (17 - 5) * 3 + 4. Só o número.", "40"),
        ("Reduza 42/98 à fração irredutível. Use a/b.", "3/7"),
    ],
    "geometria": [
        ("Um losango tem diagonais 11 e 8 cm. Qual área em cm²? Só o número.", "44"),
        ("Um hexágono regular tem lado 13 m. Qual perímetro em m? Só o número.", "78"),
    ],
    "trigonometria": [
        ("Em graus, qual o ângulo agudo cujo seno vale 1/2? Só o número.", "30"),
        ("Qual a tangente de 45 graus? Só o número.", "1"),
    ],
    "git": [
        ("Qual subcomando Git mostra a diferença entre índice e HEAD com --cached? Só o subcomando.", "diff"),
        ("Qual subcomando Git lista branches locais? Só o subcomando.", "branch"),
    ],
    "github": [
        ("No GitHub, qual abreviação inglesa de pull request? Só a sigla.", "PR"),
        ("Qual recurso do GitHub rastreia relato de bug: issue ou release? Só uma palavra.", "issue"),
    ],
    "windows": [
        ("No CMD, qual comando apenas lista o conteúdo da pasta atual? Só o comando.", "dir"),
        ("Windows 98 ou Windows 11: qual é o mais recente? Só o número.", "11"),
    ],
    "ferramentas": [
        ("Qual formato usual de dados estruturados usa objetos e arrays: JSON ou PNG?", "JSON"),
        ("Qual extensão padrão de um arquivo de texto simples: .txt ou .exe?", ".txt"),
    ],
    "algebra": [
        ("Resolva 5x - 9 = 26. Só o valor de x.", "7"),
        ("Resolva |x| = 4 com x negativo. Só o número.", "-4"),
    ],
    "funcoes": [
        ("Se f(x)=x²-3x, quanto vale f(-2)? Só o número.", "10"),
        ("Qual a raiz de f(x)=7x+21? Só o número.", "-3"),
    ],
    "matrizes": [
        ("Determinante da matriz [[4,1],[6,3]]? Só o número.", "6"),
        ("Quantas colunas tem a transposta de uma matriz 3 por 5? Só o número.", "3"),
    ],
    "vetores": [
        ("Produto escalar de (2,-3) e (4,5)? Só o número.", "-7"),
        ("Norma euclidiana do vetor (8,15)? Só o número.", "17"),
    ],
    "coordenadas": [
        ("Refleta (-7,4) no eixo y. Responda (x,y), sem espaços.", "(7,4)"),
        ("Translade (2,-6) por (-5,8). Responda (x,y), sem espaços.", "(-3,2)"),
    ],
    "probabilidade": [
        ("Urna com 3 peças azuis e 9 verdes. Probabilidade de azul em um sorteio uniforme? Fração irredutível a/b.", "1/4"),
        ("Moeda justa lançada 3 vezes. Probabilidade de 3 caras? Fração a/b.", "1/8"),
    ],
    "estatistica": [
        ("Mediana dos valores 19,2,10,8,3? Só o número.", "8"),
        ("Amplitude (máximo menos mínimo) de 4,16,9,-2? Só o número.", "18"),
    ],
    "calculo": [
        ("Derivada de x³+2x em x=2? Só o número.", "14"),
        ("Integral definida de 2x de 1 até 4? Só o número.", "15"),
    ],
    "fisica": [
        ("Força resultante em massa 3 kg com aceleração de 7 m/s²? Só o valor em N.", "21"),
        ("Um objeto de 2 kg move-se a 5 m/s. Energia cinética em joules? Só o número.", "25"),
    ],
    "geometria-computacional": [
        ("AABB [0,4]×[0,4]: o ponto (5,2) está dentro? Responda sim ou não.", "não"),
        ("A distância Manhattan de (-2,3) a (4,-1)? Só o número.", "10"),
    ],
    "animacao": [
        ("São 24 quadros por segundo constantes. Quantos quadros em 3 segundos? Só o número.", "72"),
        ("Interpolação linear de 8 para 20 com t=1/4. Só o número.", "11"),
    ],
    "linux": [
        ("Qual comando POSIX mostra o diretório de trabalho atual: pwd ou mkdir?", "pwd"),
        ("Em Linux, qual símbolo representa o diretório raiz? Só o símbolo.", "/"),
    ],
    "docker": [
        ("Qual subcomando Docker mostra logs de um contêiner? Só o subcomando.", "logs"),
        ("Em -p 8081:80, qual porta pertence ao host? Só o número.", "8081"),
    ],
    "redes": [
        ("Quantos bits há em um endereço IPv6? Só o número.", "128"),
        ("Qual protocolo normalmente resolve nomes em IP: DNS ou SSH?", "DNS"),
    ],
    "bancos-de-dados": [
        ("Qual cláusula SQL filtra linhas antes de GROUP BY? Só a palavra.", "WHERE"),
        ("Em Redis, qual comando lê o valor string de uma chave? Só o comando.", "GET"),
    ],
    "algoritmos": [
        ("Pilha LIFO recebe A, B, C. Qual item sai primeiro? Só a letra.", "C"),
        ("Qual complexidade assintótica da busca binária em vetor ordenado: O(n) ou O(log n)?", "O(log n)"),
    ],
}

# Read-only code reasoning, not compiled generation. C integers are small; no UB.
CODE_QUESTIONS = {
    "python": ("Python: print(sum([4, -2, 9])) imprime qual número?", "11"),
    "typescript": ("TypeScript: console.log([2, 5, 8].filter(n=>n>3).length) imprime qual número?", "2"),
    "javascript": ("JavaScript: console.log([3, 7, 1].map(x=>x*2)[1]) imprime qual número?", "14"),
    "c": ("C: int a=19,b=6; printf(\"%d\",a%b); imprime qual número?", "1"),
    "cpp": ("C++: std::cout << (13 / 4); imprime qual número?", "3"),
    "rust": ("Rust: println!(\"{}\", [6, 9, 2][0]); imprime qual número?", "6"),
    "go": ("Go: fmt.Println(len([]int{7, 3, 0, 8})); imprime qual número?", "4"),
    "java": ("Java: System.out.println(Math.min(12, -4)); imprime qual número?", "-4"),
    "csharp": ("C#: Console.WriteLine(Math.Abs(-19)); imprime qual número?", "19"),
    "sql": ("SQLite: SELECT 3*7-2; retorna qual número?", "19"),
    "php": ("PHP: echo count([9, 2, 6]); imprime qual número?", "3"),
    "html": ("HTML: qual tag define o título da aba, title ou h1? Escreva o nome sem sinais.", "title"),
    "css": ("CSS: width: 60px; padding: 5px; border: 2px solid; box-sizing: content-box; largura total em px?", "74"),
    "swift": ("Swift: print([8, 2, 4].count); imprime qual número?", "3"),
    "assembly": ("x86: após MOV EAX, 12; ADD EAX, 5; qual valor decimal de EAX?", "17"),
    "lua": ("Lua 5.4: print(17 // 5); imprime qual número?", "3"),
    "bash": ("Bash: echo $((9*4-1)); imprime qual número?", "35"),
    "powershell": ("PowerShell: (2,4,6,8).Count retorna qual número?", "4"),
    "pascal": ("Free Pascal: WriteLn(22 div 5); imprime qual número?", "4"),
    "ruby": ("Ruby: puts [5, 7, 3].max; imprime qual número?", "7"),
}
