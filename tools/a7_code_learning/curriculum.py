"""Original pt-BR educational corpus: deterministic families, exact math, explicit review."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

from ..a7_execution_environment.workspace import canonical, digest, require
from . import campaign, corpus, curriculum_web_navigation, curriculum_cryptography
from .curriculum_knowledge import LESSONS, DIALOGUES
from .curriculum_math_advanced import SKILLS as ADVANCED_MATH, advanced_turn
from .curriculum_math_applied import SKILLS as APPLIED_MATH, applied_turn
from .curriculum_computing import SKILLS as COMPUTING, SUBJECTS as COMPUTING_SUBJECTS, computing_turn
from .curriculum_computing_knowledge import LESSONS as COMPUTING_LESSONS, DIALOGUES as COMPUTING_DIALOGUES

SCHEMA = "A7_PT_CURRICULUM_SAMPLE_V1"
MANIFEST = "A7_PT_CURRICULUM_BATCH_V1"
GENERATOR = "a7-pt-curriculum-v1"
SUBJECTS = ("portugues","matematica","geometria","trigonometria","git","github","windows","ferramentas")
MAX_VARIANTS = 1000
ADVANCED_GENERATOR = "a7-pt-curriculum-advanced-v1"
COMBINED_GENERATOR = "a7-pt-curriculum-combined-v1"
APPLIED_GENERATOR = "a7-pt-curriculum-applied-v1"
FULL_GENERATOR = "a7-pt-curriculum-full-v1"
COMPUTING_GENERATOR = "a7-pt-curriculum-computing-v1"
COMPLETE_GENERATOR = "a7-pt-curriculum-complete-v1"
WEB_GENERATOR = "a7-pt-curriculum-web-navigation-v1"
CRYPTO_GENERATOR = "a7-pt-curriculum-cryptography-v1"
OPERATIONAL_GENERATOR = "a7-pt-curriculum-operational-v1"
OPERATIONAL_MATERIAL = {WEB_GENERATOR: curriculum_web_navigation,
                        CRYPTO_GENERATOR: curriculum_cryptography}
OPERATIONAL_PROFILES = {"web-navigation": (WEB_GENERATOR,),
                        "cryptography": (CRYPTO_GENERATOR,),
                        "operational": (WEB_GENERATOR, CRYPTO_GENERATOR)}
PROFILES = {"basic":GENERATOR,"advanced":ADVANCED_GENERATOR,"combined":COMBINED_GENERATOR,
            "applied":APPLIED_GENERATOR,"full":FULL_GENERATOR,
            "computing":COMPUTING_GENERATOR,"complete":COMPLETE_GENERATOR,
            "web-navigation":WEB_GENERATOR,"cryptography":CRYPTO_GENERATOR,
            "operational":OPERATIONAL_GENERATOR}
ORIGINS = {GENERATOR:"a7://curriculum/original-synthetic-v1",
           ADVANCED_GENERATOR:"a7://curriculum/advanced-math-v1",
           APPLIED_GENERATOR:"a7://curriculum/applied-stem-v1",
           COMPUTING_GENERATOR:"a7://curriculum/computing-v1",
           WEB_GENERATOR:"a7://curriculum/web-navigation-v1",
           CRYPTO_GENERATOR:"a7://curriculum/cryptography-v1"}
ADVANCED_SUBJECTS = ("algebra","funcoes","matrizes","vetores","coordenadas")
APPLIED_SUBJECTS = ("probabilidade","estatistica","calculo","fisica","geometria-computacional","animacao")


def profile_subjects(profile):
    require(isinstance(profile,str) and profile in PROFILES,"unknown curriculum profile")
    if profile in OPERATIONAL_PROFILES:
        return tuple(OPERATIONAL_MATERIAL[g].SUBJECT for g in OPERATIONAL_PROFILES[profile])
    full=SUBJECTS+ADVANCED_SUBJECTS+APPLIED_SUBJECTS
    return {"basic":SUBJECTS,"advanced":ADVANCED_SUBJECTS,"combined":SUBJECTS+ADVANCED_SUBJECTS,
            "applied":APPLIED_SUBJECTS,"full":full,"computing":COMPUTING_SUBJECTS,
            "complete":tuple(dict.fromkeys(full+COMPUTING_SUBJECTS))}[profile]


def supported_subjects():
    """All selectable topics, without changing the pinned legacy profiles."""
    return profile_subjects("complete")+profile_subjects("operational")


# Skills -> subject. Each has three split-specific template/numeric families.
MATH = {
    "sum":"matematica", "product":"matematica",
    "difference":"matematica", "quotient":"matematica",
    "fraction":"matematica", "percent":"matematica",
    "rectangle-area":"geometria", "square-perimeter":"geometria",
    "triangle-area":"geometria", "rectangle-perimeter":"geometria",
    "box-volume":"geometria", "circle-area":"geometria",
    "sine":"trigonometria", "cosine":"trigonometria",
    "tangent":"trigonometria", "hypotenuse":"trigonometria",
    "missing-leg":"trigonometria", "scaled-sine":"trigonometria",
}


def ratio(a,b):
    f=Fraction(a,b)
    return str(f.numerator) if f.denominator==1 else f"{f.numerator}/{f.denominator}"


def math_turn(family,i):
    require(family in MATH and type(i) is int and 1<=i<=3*MAX_VARIANTS,"invalid math variant")
    a,b=i+3,2*i+7
    if family=="sum":
        return f"Calcule {a} + {b}.",f"Somando os dois números: {a} + {b} = {a+b}."
    if family=="product":
        return f"Quanto é {a} vezes {b}?",f"Multiplicação: {a} × {b} = {a*b}."
    if family=="difference":
        return f"Subtraia {a} de {b}.",f"A diferença é {b} - {a} = {b-a}."
    if family=="quotient":
        return f"Divida {a*b} por {a}.",f"Como {a} × {b} = {a*b}, o quociente é {b}."
    if family=="fraction":
        return f"Some as frações 1/{a} e 1/{b}.",f"Com denominador comum {a*b}: ({a} + {b})/{a*b} = {ratio(a+b,a*b)}."
    if family=="percent":
        p=5+(i%91)
        return f"Calcule {p}% de {100*a}.",f"Multiplique {100*a} por {p}/100: {a*p}."
    if family=="rectangle-area":
        return f"Qual a área de um retângulo de {a} cm por {b} cm?",f"Área = base × altura = {a} × {b} = {a*b} cm²."
    if family=="square-perimeter":
        return f"Qual o perímetro de um quadrado com lado {a} m?",f"Perímetro = 4 × {a} = {4*a} m."
    if family=="triangle-area":
        return f"Um triângulo tem base {2*a} cm e altura {b} cm. Qual a área?",f"Área = base × altura / 2 = {2*a} × {b} / 2 = {a*b} cm²."
    if family=="rectangle-perimeter":
        return f"Calcule o perímetro do retângulo de lados {a} m e {b} m.",f"Perímetro = 2 × ({a} + {b}) = {2*(a+b)} m."
    if family=="box-volume":
        return f"Qual o volume de uma caixa retangular de {a} cm, {b} cm e 3 cm?",f"Volume = comprimento × largura × altura = {a} × {b} × 3 = {3*a*b} cm³."
    if family=="circle-area":
        return f"Qual a área exata, em função de π, de um círculo com raio {a} cm?",f"Área = π × raio² = {a*a}π cm²."
    # Integer right triangles; distinct offset per family avoids identical
    # numerical problems across the trigonometry splits.
    m=i+2+3*MAX_VARIANTS*list(MATH)[12:].index(family)
    opposite,adjacent,hypotenuse=2*m,m*m-1,m*m+1
    if family=="sine":
        return f"Num triângulo retângulo, o cateto oposto a θ mede {opposite} e a hipotenusa {hypotenuse}. Determine sen θ.",f"Sen θ = oposto/hipotenusa = {ratio(opposite,hypotenuse)}."
    if family=="cosine":
        return f"Num triângulo retângulo, o cateto adjacente a θ mede {adjacent} e a hipotenusa {hypotenuse}. Determine cos θ.",f"Cos θ = adjacente/hipotenusa = {ratio(adjacent,hypotenuse)}."
    if family=="tangent":
        return f"Se os catetos oposto e adjacente a θ medem {opposite} e {adjacent}, qual tg θ?",f"Tg θ = oposto/adjacente = {ratio(opposite,adjacent)}."
    if family=="hypotenuse":
        return f"Determine a hipotenusa do triângulo retângulo com catetos {opposite} e {adjacent}.",f"Pelo teorema de Pitágoras: √({opposite}² + {adjacent}²) = {hypotenuse}."
    if family=="missing-leg":
        return f"A hipotenusa mede {hypotenuse} e um cateto mede {opposite}. Qual o outro cateto?",f"Cateto = √({hypotenuse}² - {opposite}²) = {adjacent}."
    if family=="scaled-sine":
        return f"Se sen θ = {ratio(opposite,hypotenuse)} e a hipotenusa mede {2*hypotenuse}, qual o comprimento do cateto oposto?",f"Oposto = hipotenusa × sen θ = {2*opposite}."
    raise ValueError("unknown family")


def _messages(turns):
    return [dict(role=role,text=text) for q,a in turns for role,text in (("user",q),("assistant",a))]


def _record(family,subject,split,index,turns,approval,*,generator=GENERATOR):
    row=dict(schema=SCHEMA,generator=generator,language="pt-BR",family=family,
             subject=subject,split=split,variant=index,id=f"{family}-{index:04d}",
             messages=_messages(turns),origin=ORIGINS[generator],
             license=approval["license"],review=dict(reviewer=approval["reviewer"],
                  approved=approval["approved"],privacy_approved=approval["privacy_approved"]))
    return dict(row,sha256=digest(canonical(row)))


def _approval(value):
    require(isinstance(value,dict) and set(value)=={"license","reviewer","approved","privacy_approved"}
            and value["license"]=="CC0-1.0"
            and isinstance(value["reviewer"],str) and re.fullmatch("[a-zA-Z0-9_.-]{1,80}",value["reviewer"])
            and type(value["approved"]) is bool and type(value["privacy_approved"]) is bool,
            "explicit CC0 reviewer metadata required")
    require(not value["approved"] or value["privacy_approved"],"approval requires privacy review")
    return value


def _math_lesson(skill,split,i,*,generator=GENERATOR):
    offset=corpus.SPLITS.index(split)*MAX_VARIANTS
    require(type(i) is int and offset<i<=offset+MAX_VARIANTS,"variant outside split")
    q,a={GENERATOR:math_turn,ADVANCED_GENERATOR:advanced_turn,APPLIED_GENERATOR:applied_turn,
         COMPUTING_GENERATOR:computing_turn}[generator](skill,i)
    prefix={"train":"","validation":"Exercício de revisão: ","test":"Resolva e confira: "}[split]
    return prefix+q,a


def _skill_records(variants,approval,skills,*,generator=GENERATOR):
    for skill,subject in skills.items():
        for split,offset,count in (("train",0,variants),
                                   ("validation",MAX_VARIANTS,max(1,variants//8)),
                                   ("test",2*MAX_VARIANTS,max(1,variants//8))):
            for i in range(offset+1,offset+count+1):
                yield _record(skill+"-"+split,subject,split,i,
                              [_math_lesson(skill,split,i,generator=generator)],approval,
                              generator=generator)


def records(variants,approval,*,profile="basic"):
    require(type(variants) is int and 1<=variants<=MAX_VARIANTS,"variant budget exceeded")
    profile_subjects(profile)
    approval=_approval(approval)
    if profile in OPERATIONAL_PROFILES:
        require(variants==1,"operational fixtures require --variants 1")
        for generator in OPERATIONAL_PROFILES[profile]:
            material=OPERATIONAL_MATERIAL[generator]
            for family,split,subject,q,a in material.LESSONS:
                yield _record(family,subject,split,1,[(q,a)],approval,generator=generator)
            for family,split,subject,turns in material.DIALOGUES:
                yield _record(family,subject,split,1,turns,approval,generator=generator)
        return
    if profile in ("basic","combined","full","complete"):
        yield from _skill_records(variants,approval,MATH)
        for family,split,subject,q,a in LESSONS:
            yield _record(family,subject,split,1,[(q,a)],approval)
        for family,split,subject,turns in DIALOGUES:
            yield _record(family,subject,split,1,turns,approval)
    if profile in ("advanced","combined","full","complete"):
        yield from _skill_records(variants,approval,ADVANCED_MATH,generator=ADVANCED_GENERATOR)
    if profile in ("applied","full","complete"):
        yield from _skill_records(variants,approval,APPLIED_MATH,generator=APPLIED_GENERATOR)
    if profile in ("computing","complete"):
        yield from _skill_records(variants,approval,COMPUTING,generator=COMPUTING_GENERATOR)
        for family,split,subject,q,a in COMPUTING_LESSONS:
            yield _record(family,subject,split,1,[(q,a)],approval,generator=COMPUTING_GENERATOR)
        for family,split,subject,turns in COMPUTING_DIALOGUES:
            yield _record(family,subject,split,1,turns,approval,generator=COMPUTING_GENERATOR)


def validate(row):
    # Reconstruct exact authored template and derived answer, not merely its hash.
    require(isinstance(row,dict) and "family" in row and "variant" in row,"invalid curriculum row")
    family,i=row["family"],row["variant"]
    review=row.get("review")
    require(isinstance(review,dict) and set(review)=={"reviewer","approved","privacy_approved"},"invalid review")
    approval=_approval(dict(license=row.get("license"),**review))
    generator=row.get("generator")
    require(generator in ORIGINS,"unknown sample generator")
    skills={GENERATOR:MATH,ADVANCED_GENERATOR:ADVANCED_MATH,APPLIED_GENERATOR:APPLIED_MATH,
            COMPUTING_GENERATOR:COMPUTING}.get(generator,{})
    math_families={skill+"-"+split:(skill,subject,split)
                   for skill,subject in skills.items() for split in corpus.SPLITS}
    if family in math_families:
        skill,subject,split=math_families[family]
        expected=_record(family,subject,split,i,[_math_lesson(skill,split,i,generator=generator)],
                         approval,generator=generator)
    else:
        fixtures={GENERATOR:(LESSONS,DIALOGUES),
                  COMPUTING_GENERATOR:(COMPUTING_LESSONS,COMPUTING_DIALOGUES),
                  **{g:(m.LESSONS,m.DIALOGUES) for g,m in OPERATIONAL_MATERIAL.items()}}
        require(generator in fixtures,"unknown mathematical family")
        lessons,dialogues=fixtures[generator]
        options=[(s,t,[(q,a)]) for f,s,t,q,a in lessons if f==family]
        options += [(s,t,turns) for f,s,t,turns in dialogues if f==family]
        require(len(options)==1 and type(i) is int and i==1,"unknown lesson")
        split,subject,turns=options[0]
        expected=_record(family,subject,split,1,turns,approval,generator=generator)
    require(canonical(row)==canonical(expected),"curriculum template or answer mismatch")
    require(not corpus.SECRET.search(canonical(row).decode()),"possible credential")
    return row


def _counts(profile="basic"):
    return {s:dict.fromkeys(profile_subjects(profile),0) for s in corpus.SPLITS}


def _fingerprints(db,row):
    db.execute("INSERT INTO ids VALUES(?)",(row["id"],))
    for msg in row["messages"][::2]:
        key=digest(msg["text"].strip().casefold().encode("utf-8"))
        # Exact user-prompt duplicates are rejected even within one split.
        db.execute("INSERT INTO prompts VALUES(?)",(key,))


def _index():
    db=sqlite3.connect("")
    db.executescript("CREATE TABLE ids(id TEXT PRIMARY KEY); CREATE TABLE prompts(hash TEXT PRIMARY KEY);")
    return db


def export(directory,variants,approval,*,profile="basic"):
    approval=_approval(approval)
    require(type(variants) is int and 1<=variants<=MAX_VARIANTS,"variant budget exceeded")
    profile_subjects(profile)
    require(profile not in OPERATIONAL_PROFILES or variants==1,"operational fixtures require --variants 1")
    path=Path(directory)
    path.mkdir(mode=0o700)
    h=sha256()
    counts=_counts(profile)
    db=_index()
    try:
        with (path/"samples.jsonl").open("xb") as stream:
            for row in records(variants,approval,profile=profile):
                validate(row)
                _fingerprints(db,row)
                counts[row["split"]][row["subject"]]+=1
                raw=canonical(row)
                stream.write(raw)
                h.update(raw)
        require(all(n for split in counts.values() for n in split.values()),"missing subject split")
        manifest=dict(schema=MANIFEST,generator=PROFILES[profile],variants=variants,
                      counts=counts,samples_sha256=h.hexdigest(),approval=approval,
                      training_started=False,promoted=False)
        pin=campaign.save(path/"manifest.json",manifest)
        return dict(manifest=manifest,sha256=pin)
    finally:
        db.close()


def verified_rows(directory,pin,*,require_approved=True):
    """Verify the entire pinned stream before returning an iterator over its private snapshot."""
    require(isinstance(pin,str) and re.fullmatch("[0-9a-f]{64}",pin),"trusted manifest pin required")
    path=Path(directory)
    m=campaign.load(path/"manifest.json",pin)
    require(isinstance(m,dict) and m.get("schema")==MANIFEST and m.get("generator") in PROFILES.values()
            and m.get("training_started") is False and m.get("promoted") is False,
            "invalid curriculum manifest")
    approval=_approval(m["approval"])
    require(not require_approved or (approval["approved"] and approval["privacy_approved"]),
            "curriculum batch requires human review")
    profile=next(p for p,g in PROFILES.items() if g==m["generator"])
    expected=records(m["variants"],approval,profile=profile)
    counts=_counts(profile)
    h=sha256()
    db=_index()
    # A private disk-backed snapshot prevents post-verification file changes
    # from entering the caller's iterator.
    db.execute("CREATE TABLE snapshot(ordinal INTEGER PRIMARY KEY,data BLOB)")
    try:
        with (path/"samples.jsonl").open("rb") as stream:
            for i,row in enumerate(expected):
                raw=stream.readline(64*1024+1)
                require(raw==canonical(row),"missing, altered or reordered curriculum sample")
                validate(row)
                _fingerprints(db,row)
                h.update(raw)
                counts[row["split"]][row["subject"]]+=1
                db.execute("INSERT INTO snapshot VALUES(?,?)",(i,raw))
            require(not stream.read(1),"unexpected curriculum sample")
        require(counts==m["counts"] and h.hexdigest()==m["samples_sha256"],"curriculum hash mismatch")
        db.commit()
        for (raw,) in db.execute("SELECT data FROM snapshot ORDER BY ordinal"):
            yield corpus.decode(raw)
    finally:
        db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--variants",type=int,default=1)
    p.add_argument("--profile",choices=PROFILES,default="basic")
    p.add_argument("--license",choices=["CC0-1.0"],required=True)
    p.add_argument("--reviewer",required=True)
    p.add_argument("--approved",action="store_true",help="attest human content/license review")
    p.add_argument("--privacy-approved",action="store_true",help="attest human privacy review")
    a=p.parse_args()
    print(json.dumps(export(a.output,a.variants,dict(license=a.license,reviewer=a.reviewer,
                approved=a.approved,privacy_approved=a.privacy_approved),profile=a.profile),allow_nan=False))


if __name__=="__main__":
    main()
