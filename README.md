# Arisfodeles - Character switch

<p align="center">
  <img src="logo.png" alt="@arisfodeles" width="180">
</p>

O **@arisfodeles** é uma interface local simples, no navegador, com
quatro abas — **Foto** (troca a pessoa ou o fundo de uma foto),
**Inpaint** (pinte a área que deve mudar; desativado por enquanto, cinza no menu), **Foto Flow** (máscara,
guia e prompt para o Google Flow) e **Vídeo** (troca a pessoa de um
vídeo pela sua personagem) — usando o seu ComfyUI local. Você escolhe
os arquivos, aperta gerar e ele cuida do resto: manda gerar,
acompanha o progresso e entrega o resultado pronto para baixar.

Design atual: tema escuro com verde, menu Foto | Inpaint | Foto Flow | Vídeo
quase colado nos uploads, blocos alinhados nos mesmos tamanhos, seed como
checkbox "Seed fixa" e popup de pintura no Inpaint.

## Funcionalidades

- **Foto** — troca a mulher da cena pela modelo (ou só o fundo),
  mantendo pose, roupa e luz; a foto gerada vira a foto da modelo do
  vídeo num clique.
- **Inpaint** (desativado por enquanto) — editor de máscara no navegador (pincel, borracha,
  tamanho, desfazer, limpar); gera 4 opções da área pintada, com o
  resto da foto intacto.
- **Foto Flow** — veste a mulher localmente (cropped + short de
  lycra) e monta máscara, guia composta e prompt prontos para o
  Google Flow.
- **Vídeo** — segmentos automáticos de ~5s, slots selecionáveis,
  barra de progresso real, modos Replacement e Animation, Check
  mask com margem ajustável e junção automática com o áudio
  original.

## Pré-requisitos

1. **ComfyUI** instalado e **rodando** (na porta padrão 8188), com os
   nós customizados e modelos de cada aba instalados. Não precisa
   abrir nenhum workflow na tela dele; se faltar algo numa aba, a
   tela nomeia exatamente o que falta, sem bloquear as outras.
2. **Python** instalado, marcando "Add python.exe to PATH".
3. **ffmpeg** no PATH, para juntar os segmentos e colar o áudio.

Detalhes de uso e da lista de modelos: ver `COMO-USAR.txt`.

## Como abrir

Os abridores sobem o ComfyUI (porta 8188) e a interface (porta 3010)
juntos e abrem o navegador já no ponto de usar.

**Windows:** dois cliques em `ABRIR-INTERFACE.bat` dentro da pasta
`arisfodeles`, ou no terminal (PowerShell ou cmd):

```bat
cd arisfodeles
.\ABRIR-INTERFACE.bat
```

**Linux:** no terminal:

```bash
chmod +x ~/arisfodeles/abrir-arisfodeles.sh   # só na primeira vez
~/arisfodeles/abrir-arisfodeles.sh
```

## Primeira vez: aba Requisitos

Baixou o @arisfodeles e não tem ComfyUI, nós ou modelos instalados?
Abra a interface, vá na aba **Requisitos** e clique em
**Baixar e instalar requisitos**. Ele instala tudo automaticamente —
ComfyUI, nós customizados e modelos, cada um na pasta certa — com
barra de progresso, funcionando em Windows e Linux. Rodar de novo pula
o que já está completo e não apaga nada.

As LoRAs do Civitai são o único item manual, porque exigem login: a
própria aba lista cada uma com o link para baixar e colocar em
`models/loras`.
