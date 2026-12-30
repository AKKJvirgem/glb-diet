# GLB Diet em português

Quanto custa a textura de um casaco no seu jogo? Um PNG pequeno em disco pode ocupar vários MiB depois de aberto. Este utilitário lê o GLB no seu computador, agrupa imagens idênticas e mostra onde elas aparecem nos materiais.

## Teste em um minuto

Baixe o ZIP em **Code → Download ZIP**, extraia a pasta e abra o terminal nela. Use Python 3.10 ou superior. No Windows, troque `python` por `py` se necessário.

```sh
python demo.py
python diet.py sample.glb
python diet.py sample.glb --budget 12 --protect 1
```

O exemplo cria um arquivo de teste sem geometria e se recusa a substituir um arquivo existente. A imagem 1 é o mapa de normais. Os IDs 0 e 2 representam o mesmo tecido. Se puder compartilhar esse tecido, o custo estimado cai de 48,00 para 26,67 MiB. Com o tecido em 1024 × 1024, a projeção chega a 10,67 MiB.

## Use no seu modelo

1. Exporte uma cópia em glTF Binary (.glb) com imagens incorporadas.
2. Execute `python diet.py "meu modelo.glb"` e localize os materiais pelo nome. O ID é o índice da imagem dentro deste arquivo e pode mudar após uma exportação.
3. Defina um orçamento em MiB. Exemplo com dois IDs protegidos e lado maior mínimo de 512 pixels.

```sh
python diet.py "meu modelo.glb" --budget 32 --floor 512 --protect 0 --protect 3
```

4. Confira visualmente cada sugestão. No Blender, duplique a imagem antes de redimensionar, salve a cópia e aponte os materiais corretos para ela. Verifique espaço de cor, transparência e filtros antes de reutilizar uma imagem.
5. Exporte com outro nome e rode `python compare.py antes.glb depois.glb`. Teste também no dispositivo de destino.

O plano considera RGBA8 sem compressão e todos os mipmaps. Não mede a memória real do jogo. Imagens externas, data URIs ou formatos desconhecidos deixam o resultado parcial. O programa nunca altera o GLB.
