"""Exact applied STEM exercises: probability, calculus, physics and procedural 2D."""
from fractions import Fraction

MAX_VARIANTS = 1000
SKILLS = {
    "prob-single":"probabilidade", "prob-complement":"probabilidade",
    "prob-independent":"probabilidade", "prob-without-replacement":"probabilidade",
    "prob-conditional":"probabilidade",
    "stats-mean":"estatistica", "stats-median":"estatistica", "stats-mode":"estatistica",
    "stats-variance":"estatistica", "stats-weighted-mean":"estatistica",
    "limit-continuous":"calculo", "limit-removable":"calculo", "derivative-power":"calculo",
    "derivative-product":"calculo", "derivative-chain":"calculo", "integral-definite":"calculo",
    "uniform-motion":"fisica", "accelerated-position":"fisica", "accelerated-velocity":"fisica",
    "acceleration":"fisica", "net-force":"fisica", "kinetic-energy":"fisica",
    "orientation-2d":"geometria-computacional", "aabb-intersection":"geometria-computacional",
    "point-in-rectangle":"geometria-computacional", "polygon-area":"geometria-computacional",
    "axis-segment-intersection":"geometria-computacional",
    "lerp-position":"animacao", "bezier-quadratic":"animacao", "bezier-cubic":"animacao",
    "smoothstep":"animacao", "de-casteljau":"animacao",
}


def _rat(x):
    return str(Fraction(x))


def _pt(x,y):
    return f"({_rat(x)}, {_rat(y)})"


def applied_turn(skill,i):
    if skill not in SKILLS or type(i) is not int or not 1<=i<=3*MAX_VARIANTS:
        raise ValueError("invalid applied exercise")
    n=i+12
    a=2+i%7
    b=i%11-5
    c=1+i%5
    t=Fraction(c,6)
    u=1-t

    if skill=="prob-single":
        return (f"Uma urna tem {a} bolas azuis e {n-a} verdes. Ao retirar uma ao acaso, qual a probabilidade de azul?",
                f"Casos favoráveis/total = {a}/{n} = {_rat(Fraction(a,n))}.")
    if skill=="prob-complement":
        return (f"Em {n} resultados equiprováveis, {a} são falhas. Qual a probabilidade de não ocorrer falha?",
                f"P(não falhar) = 1 - {a}/{n} = {_rat(1-Fraction(a,n))}.")
    if skill=="prob-independent":
        return (f"Dois eventos independentes têm probabilidades {a}/{n} e {c}/6. Qual a probabilidade de ambos?",
                f"Para eventos independentes, multiplique: P(A∩B) = {_rat(Fraction(a,n)*t)}.")
    if skill=="prob-without-replacement":
        return (f"Uma caixa tem {a} peças vermelhas em {n}. Sorteando duas sem reposição, qual a probabilidade de ambas vermelhas?",
                f"P = ({a}/{n}) × ({a-1}/{n-1}) = {_rat(Fraction(a*(a-1),n*(n-1)))}.")
    if skill=="prob-conditional":
        return (f"Um lote contém {n} itens, dos quais {a+c} foram inspecionados e {c} dos inspecionados passaram. Qual P(passar | inspecionado)?",
                f"Restrinja o espaço aos {a+c} inspecionados: {_rat(Fraction(c,a+c))}.")

    if skill=="stats-mean":
        return (f"Determine a média aritmética dos valores {n}, {n+a} e {n+b}.",
                f"Some e divida pela quantidade: {_rat(Fraction(3*n+a+b,3))}.")
    if skill=="stats-median":
        return (f"Calcule a mediana do conjunto {n+a}, {n-1}, {n}, {n+1}, {n-a}.",
                f"Na ordem crescente, o valor central é {n}.")
    if skill=="stats-mode":
        return (f"Qual a moda dos dados {n}, {n+a}, {n}, {n+c+1}, {n}?",
                f"O valor com maior frequência, três ocorrências, é {n}.")
    if skill=="stats-variance":
        return (f"Calcule a variância populacional das observações 0 e {n}.",
                f"A média é {_rat(Fraction(n,2))}; a média dos quadrados dos desvios é {_rat(Fraction(n*n,4))}.")
    if skill=="stats-weighted-mean":
        return (f"Calcule a média ponderada de {n} com peso {a} e {n+b} com peso {c}.",
                f"Divida a soma ponderada pela soma dos pesos: {_rat(Fraction(a*n+c*(n+b),a+c))}.")

    if skill=="limit-continuous":
        return (f"Qual o limite de {a}x² + ({b}) quando x tende a {n}?",
                f"O polinômio é contínuo; substitua x = {n}: {a*n*n+b}.")
    if skill=="limit-removable":
        return (f"Calcule o limite de (x² - {n*n})/(x - {n}) quando x tende a {n}.",
                f"Para x ≠ {n}, fatore e simplifique para x + {n}. Limite: {2*n}.")
    if skill=="derivative-power":
        return (f"Calcule f'({n}) para f(x) = {a}x³ + ({b})x.",
                f"Pela regra da potência, f'(x) = {3*a}x² + ({b}). Valor: {3*a*n*n+b}.")
    if skill=="derivative-product":
        return (f"Calcule h'({n}) para h(x) = (x + {a})(x² + {c}).",
                f"Regra do produto: h'(x) = x² + {c} + 2x(x + {a}). Valor: {n*n+c+2*n*(n+a)}.")
    if skill=="derivative-chain":
        return (f"Calcule f'({n}) para f(x) = ({a}x + ({b}))².",
                f"Regra da cadeia: f'(x) = 2({a}x + ({b})) × {a}. Valor: {2*a*(a*n+b)}.")
    if skill=="integral-definite":
        return (f"Calcule a integral definida de {a}x + ({b}) de x = 0 até x = {n}.",
                f"Uma primitiva é ({a}/2)x² + ({b})x. A diferença nos limites é {_rat(Fraction(a*n*n,2)+b*n)}.")

    if skill=="uniform-motion":
        return (f"Um objeto começa na posição {b} m e se move a {a} m/s durante {n} s com velocidade constante. Qual a posição final?",
                f"s = s₀ + vt = {b} + {a} × {n} = {b+a*n} m.")
    if skill=="accelerated-position":
        return (f"Um objeto parte de {b} m com velocidade {c} m/s e aceleração constante {a} m/s² durante {n} s. Determine a posição.",
                f"s = s₀ + v₀t + at²/2 = {_rat(b+c*n+Fraction(a*n*n,2))} m.")
    if skill=="accelerated-velocity":
        return (f"Uma partícula tem velocidade inicial {b} m/s e aceleração constante {a} m/s². Determine a velocidade após {n} s.",
                f"v = v₀ + at = {b+a*n} m/s.")
    if skill=="acceleration":
        return (f"Em {n} s, a velocidade de uma partícula passa de {b} para {b+a*n} m/s. Determine a aceleração média.",
                f"a_m = Δv/Δt = {a} m/s².")
    if skill=="net-force":
        return (f"Uma massa de {n} kg sofre aceleração de {a} m/s². Qual o módulo da força resultante?",
                f"F = ma = {n*a} N.")
    if skill=="kinetic-energy":
        return (f"Qual a energia cinética de um corpo de massa {n} kg e velocidade de módulo {a} m/s?",
                f"E_c = mv²/2 = {_rat(Fraction(n*a*a,2))} J.")

    if skill=="orientation-2d":
        y=b if b else 0
        result="anti-horário" if y>0 else "horário" if y<0 else "colinear"
        return (f"No plano cartesiano (y para cima), determine a orientação de A = (0, 0), B = ({n}, 0), C = ({a}, {y}).",
                f"O determinante (B-A)×(C-A) é {n*y}; classificação: {result}.")
    if skill=="aabb-intersection":
        # Closed rectangles: touching boundary counts as intersection.
        x=n+a+(i%3-1)
        intersects=x<=n+a
        return (f"Retângulos fechados A=[{n},{n+a}]×[0,{c}] e B=[{x},{x+a}]×[0,{c}]. As AABBs se intersectam, contando contato de borda?",
                f"Os intervalos em y coincidem; em x {'há interseção' if intersects else 'há separação'}. Resultado: {'sim' if intersects else 'não'}.")
    if skill=="point-in-rectangle":
        x=n+(i%3-1)
        inside=n<=x<=n+a
        return (f"O ponto ({x}, {c}) pertence ao retângulo fechado [{n},{n+a}]×[0,{c}]?",
                f"Verifique os dois intervalos incluindo as bordas. Resultado: {'sim' if inside else 'não'}.")
    if skill=="polygon-area":
        return (f"Calcule a área do triângulo de vértices (0, 0), ({n}, 0), ({a}, {c}) pela fórmula do cadarço.",
                f"Metade do módulo da soma orientada é {_rat(Fraction(n*c,2))} unidades².")
    if skill=="axis-segment-intersection":
        x=n+(i%3-1)
        exists=0<=x<=n
        return (f"O segmento horizontal fechado de (0, {c}) a ({n}, {c}) cruza o segmento vertical de ({x}, 0) a ({x}, {c+1})?",
                f"A coordenada y = {c} está no intervalo vertical. x {'está' if exists else 'não está'} no intervalo horizontal. Resultado: {'sim, em '+_pt(x,c) if exists else 'não'}.")

    p0=(n,b)
    p1=(n+a,b+c)
    p2=(n+2*a,b-c)
    p3=(n+3*a,b)
    if skill=="lerp-position":
        result=tuple(u*x+t*y for x,y in zip(p0,p1))
        return (f"Interpole linearmente P₀={_pt(*p0)} e P₁={_pt(*p1)} no parâmetro t={_rat(t)}.",
                f"P(t) = (1-t)P₀ + tP₁ = {_pt(*result)}.")
    if skill=="bezier-quadratic":
        result=tuple(u*u*x+2*u*t*y+t*t*z for x,y,z in zip(p0,p1,p2))
        return (f"Avalie a Bézier quadrática com P₀={_pt(*p0)}, P₁={_pt(*p1)}, P₂={_pt(*p2)} em t={_rat(t)}.",
                f"B(t) = (1-t)²P₀ + 2(1-t)tP₁ + t²P₂ = {_pt(*result)}.")
    if skill=="bezier-cubic":
        result=tuple(u**3*w+3*u*u*t*x+3*u*t*t*y+t**3*z for w,x,y,z in zip(p0,p1,p2,p3))
        return (f"Avalie a Bézier cúbica com P₀={_pt(*p0)}, P₁={_pt(*p1)}, P₂={_pt(*p2)}, P₃={_pt(*p3)} em t={_rat(t)}.",
                f"B(t) = (1-t)³P₀ + 3(1-t)²tP₁ + 3(1-t)t²P₂ + t³P₃ = {_pt(*result)}.")
    if skill=="smoothstep":
        value=n+(a)*(3*t*t-2*t**3)
        return (f"Anime um valor de {n} até {n+a} com smoothstep s(t)=3t²-2t³ em t={_rat(t)}. Qual o valor interpolado?",
                f"Use x(t)=x₀+(x₁-x₀)s(t): {_rat(value)}.")
    if skill=="de-casteljau":
        q0=tuple(u*x+t*y for x,y in zip(p0,p1))
        q1=tuple(u*x+t*y for x,y in zip(p1,p2))
        result=tuple(u*x+t*y for x,y in zip(q0,q1))
        return (f"Pelo algoritmo de De Casteljau, calcule o ponto da Bézier de controles {_pt(*p0)}, {_pt(*p1)}, {_pt(*p2)} em t={_rat(t)}.",
                f"Primeiro interpole os pares vizinhos: Q₀={_pt(*q0)}, Q₁={_pt(*q1)}. Interpole Q₀ e Q₁: {_pt(*result)}.")
    raise ValueError("unknown applied skill")
