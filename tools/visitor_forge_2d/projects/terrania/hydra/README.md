# Hidra verde — estudo volumétrico V01

Rascunho de autoria; não aprovado nem integrado ao Terrania. A referência de imagem original não foi recuperada nesta sessão; proporções, materiais, nomes e timings das cinco ações são hipóteses de trabalho, não medições. A câmera e a luz vêm do perfil Terrania. As quatro direções reais são responsabilidade do exportador, sem espelhamento.

A partir de tools/visitor_forge_2d, com o pacote instalado:

```sh
python -m visitor_forge_2d.volume_design_form check --form projects/terrania/hydra/hydra_v01.form.json
python -m visitor_forge_2d.volume_design_form compile --form projects/terrania/hydra/hydra_v01.form.json > /tmp/hydra_v01.json
python -m visitor_forge_2d.volume_animation_preview --recipe /tmp/hydra_v01.json --clips projects/terrania/hydra/hydra_v01.clips.json --output /tmp/hydra_v01_preview --size 144
```

A primeira prévia é diagnóstico, não tamanho final de sprite. Antes de publicação, inspecionar recortes, silhueta nas quatro direções, articulações de mandíbula e pescoços, contatos das quatro patas e pose de morte (o solver atual usa as patas como suporte, inclusive no último quadro). Se a pose exigir suporte corporal, tratar isso como melhoria genérica do motor, sem correções de pixels específicas. Depois medir altura real, escolher escala proporcional e verificar orçamento agregado de bytes. Não enviar ao CH Blender antes da validação procedural e não fazer merge antes do CI verde.
