# @arijutsu - Character switch.

<p align="center">
  <img src="banner-readme-@arijutsu.png" alt="@arijutsu" width="100%">
</p>

O **@arijutsu** troca a pessoa de um vídeo pela sua personagem, usando o seu
ComfyUI local. Você escolhe o vídeo original e a foto da personagem, clica nos
segmentos que quer gerar e aperta **Gerar com arijutsu**. Ele cuida do resto:
manda gerar, acompanha o progresso, baixa os segmentos, junta tudo e entrega o
vídeo final.

## Funcionalidades

- **Segmentos automáticos** — qualquer duração de vídeo: os segmentos de ~5s
  são criados automaticamente, sem montar workflow na mão.
- **Slots selecionáveis** — clique num card para selecionar ou ignorar o
  segmento. Card ignorado não gera. Atalhos "Todos" e "Só o primeiro
  (teste 5s)" para testar rápido antes do vídeo inteiro.
- **Barra de progresso real** — acompanha os steps da geração no ComfyUI,
  com percentual, tempo decorrido e tempo restante estimado.
- **Modos Replacement e Animation** — Replacement troca a pessoa e mantém o
  fundo original do vídeo; Animation recria a cena com a personagem.
- **Junção automática** — os segmentos gerados são baixados e juntados num
  vídeo final único, pronto para assistir e baixar na própria tela.

## Pré-requisitos

1. **ComfyUI** instalado e **rodando** (o programa aberto, na porta padrão
   8188), com os nós customizados que você já usa para esse tipo de geração
   (VideoHelperSuite e afins) instalados. Não precisa abrir nenhum workflow
   na tela dele.
2. **Modelos** abaixo instalados nas pastas correspondentes do seu ComfyUI
   (`diffusion_models` / `loras` / `text_encoders` / `vae` / `clip_vision` /
   `checkpoints`, conforme o tipo de cada um), com os nomes exatamente iguais:
   - `Wan21_I2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors`
   - `clip_vision_h.safetensors`
   - `sam3.1_multiplex_fp16.safetensors`
   - `umt5_xxl_fp8_e4m3fn_scaled.safetensors`
   - `wan2.1_14B_SCAIL_2_fp8_scaled.safetensors`
   - `wan_2.1_vae.safetensors`
3. **Python** instalado (https://www.python.org/downloads/, marcando
   "Add python.exe to PATH"). Nenhum pacote extra é necessário.
4. **ffmpeg** no PATH (usado para juntar os segmentos de vídeos longos).

## Como usar

1. Abra o ComfyUI e deixe ele rodando.
2. Dê dois cliques em `ABRIR-INTERFACE.bat`. O navegador abre em
   http://127.0.0.1:3010 com a interface do @arijutsu.
3. Escolha o vídeo original (o movimento que a personagem vai copiar) e a
   foto da personagem. Dica: a foto funciona melhor quando a personagem já
   está num fundo parecido com o do vídeo; fundo branco de estúdio pode
   deixar uma bordinha clara ao redor dela.
4. Os segmentos aparecem como cards. Clique num card para selecionar ou
   ignorar o segmento — Card ignorado não gera. Para um teste rápido, use
   "Só o primeiro (teste 5s)".
5. Escolha o modo: **Replacement** ou **Animation**.
6. Aperte **Gerar com arijutsu** e acompanhe a barra de progresso no rodapé.
   Cada segmento de ~5s leva em média ~22 min numa RTX 2060 SUPER; placas
   mais fortes geram bem mais rápido. Para vídeos longos, deixe o PC sem
   dormir durante a geração.
7. Quando terminar, assista e baixe o vídeo final na própria tela. Os
   arquivos também ficam na pasta `saidas`.

## Problemas comuns

- **Bolinha vermelha em "ComfyUI" no topo:** o ComfyUI não está aberto ou
  não está na porta 8188. Abra o ComfyUI e recarregue a página.
- **Erro de modelo não encontrado:** confira se todos os modelos da lista
  acima estão nas pastas certas do ComfyUI, com os nomes exatamente iguais.
- **A geração demora muito:** é normal em placas de 8 GB. Teste primeiro só
  o primeiro segmento antes de mandar o vídeo inteiro.

Veja também o `COMO-USAR.txt` incluído no pacote.
