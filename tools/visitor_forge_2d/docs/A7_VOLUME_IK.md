# Cinemática inversa e contatos nas animações volumétricas

Os contratos `A7_VOLUME_RIG_V1` e `A7_VOLUME_CLIP_V1` aceitam controles opcionais. A malha segue em XYZ com Z para cima e todas as distâncias são expressas nas unidades da receita. A instalação e os comandos existentes também aceitam os campos novos.

## Cadeias e alvos

Declare um ID em `rig.ikChains` para cada cadeia. `joints` percorre de 3 a 64 pivôs ligados diretamente de pai para filho, a partir do pivô que fica preso ao pai da cadeia. Uma junta só pode pertencer a uma cadeia de IK. Uma cadeia pode descender de outra.

```json
{
  "arm_l": {
    "joints": ["shoulder_l", "elbow_l", "wrist_l"],
    "pole": [0.55, -0.8, 1.8],
    "limits": [[5, 145]]
  }
}
```

O polo é uma posição no espaço de repouso da malha que acompanha o pai da cadeia e escolhe o lado da flexão. Em `limits`, cada junta interna recebe `[mínimo, máximo]` em graus ou `null`. Zero representa extensão reta, e 180 representa flexão completa. O solver usa a solução analítica de dois segmentos nos membros típicos e FABRIK com projeção de limites nas cadeias maiores. Cada segmento mantém seu comprimento. Alvos inviáveis produzem uma pose válida e o solver informa a distância restante. Cadeias longas com limites estreitos podem deixar erro residual em alvos viáveis após o limite de iterações.

Em `clip.ikTargets`, use o ID da cadeia para definir uma lista de chaves espaciais.

```json
{
  "arm_l": [
    {"time": 0, "position": [0.65, 0, 1.35], "blend": 0},
    {"time": 0.5, "position": [0.55, -0.6, 1.7], "blend": 1},
    {"time": 1, "position": [0.65, 0, 1.35], "blend": 0}
  ]
}
```

Os tempos vão de 0 a 1 e, em loops, os extremos coincidem. A posição se refere aos eixos da malha antes da translação de aterramento. `blend` suaviza a passagem da pose FK para a solução IK, entre 0 e 1. Durante essa passagem, uma pose FK fora dos limites é corrigida progressivamente. As chaves também aceitam `pole` em coordenadas da pose e `orientation` XYZ em graus para a junta terminal. Declare cada um desses campos em todas as chaves se for usá-lo. A interpolação da orientação usa o arco curto de rotação.

## Pés, pelve e movimento

`clip.footIK.contacts` agenda contatos independentes. Cada item declara a `chain` da perna, a `part` rígida em `groundParts` ligada à junta terminal, `start`, `end`, `anchor` e `blend`. Um intervalo com `start > end` cruza o fim do loop. A fase `anchor` deve cair no apoio pleno. `blend` é o comprimento normalizado de cada transição. Um contato estacionário pode cobrir o loop inteiro com `start: 0`, `end: 1` e `blend: 0`.

`orientation` é a rotação XYZ da peça em apoio, em graus, e o piso fica na altura do vértice mais baixo das peças rígidas de apoio presas ao tornozelo. O pivô se fixa em XYZ no apoio pleno quando a perna consegue alcançar o alvo. Os valores `maxPelvisHeight` e `maxPelvisShift` limitam o ajuste vertical e horizontal da raiz. `load` ajusta a participação de um pé na transferência de peso. Pés em transição ou balanço recebem correção ascendente quando o ajuste da pelve os levaria abaixo do chão e houver algum apoio. O controle usa um plano horizontal e relata erros de alcance quando as restrições entram em conflito.

`cycleTravel: [dx, dy, 0]` informa o deslocamento horizontal por ciclo para compensar o movimento externo do personagem durante o apoio. O sprite continua a usar um quadro de referência local. O uso em jogo requer que a translação externa siga esse vetor ao longo do ciclo. Os intervalos `airPhases` mantêm o arco aéreo existente e ficam fora dos intervalos de contato. Uma receita pode continuar usando `footContacts` para o modo legado.

## Equipamentos rígidos

Vincule cada peça de equipamento à junta que a transporta. Um escudo pode acompanhar o antebraço, uma espada ou um cajado pode acompanhar o punho, e um acessório pode ter juntas filhas com rotação própria. O mesmo transform rígido mantém a escala e os materiais da peça.

Use `rig.equipmentContacts` para definir e nomear contatos. `part` indica a peça rígida, `socket` é o ponto na peça e `effector` o ponto correspondente do membro, ambos no espaço de repouso da malha. Use `joint` para observar um contato passivo ou `chain` para resolver uma cadeia até o encaixe. Um encaixe ativo acompanha a orientação da peça, com ajuste XYZ opcional em `orientation`. Habilite contatos em `clip.equipmentContacts` com o ID e um peso de 0 a 1. Em uma empunhadura de duas mãos, vincule a arma à mão que a conduz e resolva a outra mão até seu próprio encaixe na arma. Cada cadeia aceita um único controle por clipe. Dependências cíclicas são rejeitadas.

## Validação e exportação

`clip_samples` disponibiliza pivôs, apoios, cargas e erros de encaixe para a mesma timeline usada na renderização. `volume_animation_review` gera atlas, prévias e pranchas de revisão para duas versões de uma animação. O JSON mede deslizamento, erro de contato, penetração, alongamento, desvio de flexão, variações de posição e velocidade, emenda de loop, tamanho e tempo de CPU. O relatório emite achados técnicos sujeitos à revisão visual humana.

A exportação usa a projeção real nas quatro direções e PNG RGBA. A prévia aceita quadros de até 1.024 px e limita apenas o tamanho da imagem usada para compor o GIF de revisão. A referência de 96 px para humanoides e o orçamento padrão de 1.000.000 bytes continuam nos respectivos perfis e na entrega. O relatório informa o tamanho do atlas por clipe. Consulte também o contrato de entrega para o orçamento por asset.

O piloto usa a caminhada e a corrida do Pirata Abissal V4. A configuração de IK é aplicada em memória sobre as mesmas geometrias e chaves FK. A caminhada compara uma agenda com apoio simultâneo e a corrida mantém os intervalos aéreos da receita.

As [pranchas e métricas do piloto](ik-review/README.md) incluem caminhada, corrida, empunhadura dupla e escudo.

```sh
python tools/visitor_forge_2d/examples/volume_ik_pilot.py out/ik-pirate --size 96
python -m pytest -q tools/visitor_forge_2d/tests_browser/test_volume_ik_review.py
```
