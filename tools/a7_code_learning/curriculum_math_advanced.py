"""Original exact STEM exercises for algebra, functions and 2D geometry."""
from fractions import Fraction

MAX_VARIANTS = 1000
SKILLS = {
    "linear-equation":"algebra", "linear-system":"algebra", "factored-quadratic":"algebra",
    "distributive":"algebra", "linear-inequality":"algebra", "arithmetic-progression":"algebra",
    "affine-value":"funcoes", "affine-zero":"funcoes", "inverse-function":"funcoes",
    "composition":"funcoes", "quadratic-vertex":"funcoes", "piecewise":"funcoes",
    "matrix-add":"matrizes", "matrix-multiply":"matrizes", "matrix-determinant":"matrizes",
    "matrix-inverse":"matrizes", "matrix-transpose":"matrizes", "matrix-vector":"matrizes",
    "vector-add":"vetores", "vector-subtract":"vetores", "vector-dot":"vetores",
    "vector-cross-2d":"vetores", "vector-norm":"vetores", "vector-projection":"vetores",
    "point-midpoint":"coordenadas", "point-distance":"coordenadas",
    "point-translation":"coordenadas", "point-scale-center":"coordenadas",
    "point-rotation":"coordenadas", "canvas-rotation":"coordenadas",
    "point-reflection":"coordenadas", "affine-order":"coordenadas",
}


def _fraction(x):
    return str(Fraction(x))


def _point(x,y):
    return f"({_fraction(x)}, {_fraction(y)})"


def _matrix(a,b,c,d):
    return f"[[{_fraction(a)}, {_fraction(b)}], [{_fraction(c)}, {_fraction(d)}]]"


def advanced_turn(skill,i):
    """Return prompt and worked answer, using integer/Fraction arithmetic only."""
    if skill not in SKILLS or type(i) is not int or not 1<=i<=3*MAX_VARIANTS:
        raise ValueError("invalid advanced exercise")
    n=i+2
    a=2+i%7
    b=i%11-5
    c=1+i%5

    if skill=="linear-equation":
        rhs=a*n+b
        return (f"Resolva {a}x + ({b}) = {rhs}.",
                f"Subtraia {b} dos dois lados e divida por {a}: x = {_fraction(Fraction(rhs-b,a))}.")
    if skill=="linear-system":
        # x=n, y=b; determinant 1.
        return (f"Resolva o sistema x + y = {n+b}; x + 2y = {n+2*b}.",
                f"Subtraia a primeira equação da segunda: y = {b}. Substituindo, x = {n}. Solução: {_point(n,b)}.")
    if skill=="factored-quadratic":
        return (f"Quais são as raízes de (x - {n})(x + {a}) = 0?",
                f"Um dos fatores deve ser zero. As raízes são x = {n} ou x = {-a}.")
    if skill=="distributive":
        return (f"Expanda {a}(x + {n}) + ({b})x.",
                f"Distribua e reúna termos semelhantes: ({a+b})x + {a*n}.")
    if skill=="linear-inequality":
        return (f"Resolva -{a}x + ({b}) > {-a*n+b}.",
                f"Subtraia {b} e divida por -{a}; o sinal se inverte: x < {n}.")
    if skill=="arithmetic-progression":
        return (f"Uma PA começa em {b}, tem razão {a} e n = {n}. Determine o termo de ordem n.",
                f"a_n = a_1 + (n - 1)r = {b} + ({n} - 1) × {a} = {b+(n-1)*a}.")

    if skill=="affine-value":
        return (f"Se f(x) = {a}x + ({b}), calcule f({n}).",
                f"Substitua x por {n}: {a} × {n} + ({b}) = {a*n+b}.")
    if skill=="affine-zero":
        return (f"Encontre o zero de f(x) = {a}x - {n}.",
                f"Iguale f(x) a zero: {a}x = {n}, logo x = {_fraction(Fraction(n,a))}.")
    if skill=="inverse-function":
        return (f"Se f(x) = {a}x + ({b}), qual é f⁻¹({n})?",
                f"Resolva {a}x + ({b}) = {n}: f⁻¹({n}) = {_fraction(Fraction(n-b,a))}.")
    if skill=="composition":
        return (f"Considere f(x) = {a}x + ({b}) e g(x) = x - {c}. Calcule f(g({n})).",
                f"Primeiro g({n}) = {n-c}. Depois f({n-c}) = {a*(n-c)+b}.")
    if skill=="quadratic-vertex":
        return (f"Qual é o vértice da parábola f(x) = {a}(x - {n})² + ({b})?",
                f"Na forma a(x - h)² + k, o vértice é (h, k): {_point(n,b)}.")
    if skill=="piecewise":
        x=-n if i%2 else n
        value=x+b if x<0 else a*x
        branch="x + b" if x<0 else "ax"
        return (f"Uma função vale x + ({b}) se x < 0, e {a}x se x ≥ 0. Calcule f({x}).",
                f"Escolha o ramo {branch} pelo sinal de x. Resultado: {value}.")

    if skill=="matrix-add":
        return (f"Some as matrizes {_matrix(n,a,b,c)} e {_matrix(b,c,a,1)}.",
                f"Some entradas da mesma posição: {_matrix(n+b,a+c,b+a,c+1)}.")
    if skill=="matrix-multiply":
        return (f"Calcule AB, com A = {_matrix(n,a,b,c)} e B = {_matrix(1,b,a,c)}.",
                f"Linha de A vezes coluna de B: {_matrix(n+a*a,n*b+a*c,b+c*a,b*b+c*c)}.")
    if skill=="matrix-determinant":
        return (f"Calcule o determinante da matriz {_matrix(n,a,b,c)}.",
                f"Determinante 2×2 = ad - bc = {n} × {c} - ({a} × {b}) = {n*c-a*b}.")
    if skill=="matrix-inverse":
        return (f"Determine a inversa da matriz triangular {_matrix(a,n,0,1)}.",
                f"O determinante é {a}, não nulo. Inversa: {_matrix(Fraction(1,a),Fraction(-n,a),0,1)}.")
    if skill=="matrix-transpose":
        return (f"Transponha a matriz {_matrix(n,a,b,c)}.",
                f"Troque linhas por colunas: {_matrix(n,b,a,c)}.")
    if skill=="matrix-vector":
        return (f"Calcule o produto da matriz {_matrix(a,b,c,1)} pelo vetor coluna {_point(n,b)}.",
                f"Cada linha fornece uma coordenada: {_point(a*n+b*b,c*n+b)}.")

    if skill=="vector-add":
        return (f"Some os vetores u = {_point(n,b)} e v = {_point(a,c)}.",
                f"Some componente a componente: {_point(n+a,b+c)}.")
    if skill=="vector-subtract":
        return (f"Calcule u - v para u = {_point(n,b)} e v = {_point(a,c)}.",
                f"Subtraia as componentes na ordem u - v: {_point(n-a,b-c)}.")
    if skill=="vector-dot":
        return (f"Calcule o produto escalar de {_point(n,b)} e {_point(a,c)}.",
                f"Multiplique componentes correspondentes e some: {n*a+b*c}.")
    if skill=="vector-cross-2d":
        return (f"Calcule o determinante orientado dos vetores 2D u = {_point(n,b)} e v = {_point(a,c)}.",
                f"u_x v_y - u_y v_x = {n*c-b*a}.")
    if skill=="vector-norm":
        return (f"Qual a norma euclidiana do vetor {_point(3*n,-4*n)}?",
                f"Norma = √(({3*n})² + ({-4*n})²) = {5*n}.")
    if skill=="vector-projection":
        return (f"Projete o vetor u = {_point(n,b)} sobre v = {_point(a,1)}.",
                f"Proj_v(u) = (u·v)/(v·v) × v = {_point(Fraction((n*a+b)*a,a*a+1),Fraction(n*a+b,a*a+1))}.")

    if skill=="point-midpoint":
        return (f"Calcule o ponto médio entre A = {_point(n,b)} e B = {_point(a,c)}.",
                f"Faça a média das coordenadas: {_point(Fraction(n+a,2),Fraction(b+c,2))}.")
    if skill=="point-distance":
        return (f"Qual a distância entre A = {_point(b,c)} e B = {_point(b+3*n,c+4*n)}?",
                f"As diferenças são {3*n} e {4*n}; a distância euclidiana é {5*n}.")
    if skill=="point-translation":
        return (f"Translade o ponto {_point(n,b)} pelo deslocamento {_point(a,-c)}.",
                f"Some o deslocamento às coordenadas: {_point(n+a,b-c)}.")
    if skill=="point-scale-center":
        return (f"Escale P = {_point(n,b)} por {a} em x e {c} em y, com centro C = {_point(1,-1)}.",
                f"Use C + S(P - C): {_point(1+a*(n-1),-1+c*(b+1))}.")
    if skill=="point-rotation":
        return (f"No plano cartesiano (y para cima), gire {_point(n,b)} em +90° em torno da origem.",
                f"O giro anti-horário transforma (x, y) em (-y, x): {_point(-b,n)}.")
    if skill=="canvas-rotation":
        return (f"No sistema de tela (x para direita, y para baixo), gire visualmente 90° no sentido horário o ponto {_point(n,b)} em torno da origem.",
                f"Nesse sistema, o giro visual horário usa (x, y) → (-y, x): {_point(-b,n)}.")
    if skill=="point-reflection":
        return (f"Reflita {_point(n,b)} em relação à reta vertical x = {a}.",
                f"x' = 2a - x e y' = y: {_point(2*a-n,b)}.")
    if skill=="affine-order":
        return (f"Em 2D, aplique primeiro escala uniforme {a} ao ponto {_point(n,b)} e depois translação {_point(c,1)}. Qual o resultado?",
                f"A ordem é T(S(P)): {_point(a*n+c,a*b+1)}.")
    raise ValueError("unknown advanced skill")
