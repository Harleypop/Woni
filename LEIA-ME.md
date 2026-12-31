# Woni

Baixador de vídeos para Windows (yt-dlp + ffmpeg) que abre na própria janela.

## Arquivos

| arquivo | o que é |
|---|---|
| `baixador.py` | o programa: servidor local, lógica do yt-dlp e a janela (pywebview) |
| `index.html` | a interface (tela principal e ajustes) |
| `build.bat` | gera `Woni.exe` e o pacote `.rar` para distribuir |
| `requirements.txt` | dependências do Python |
| `icone.ico` | ícone do .exe |

## Gerar o .exe (no Windows)

1. Instale o Python 3.10 ou mais novo em python.org, marcando **"Add python.exe to PATH"**.
2. Copie esta pasta para o PC e dê dois cliques em **`build.bat`**.

O script faz tudo sozinho:

1. instala/atualiza `yt-dlp[default]`, `pywebview` e `pyinstaller`;
2. gera `Woni.exe` com PyInstaller (`--onefile --windowed`, `index.html` via `--add-data` com caminho absoluto, `--collect-submodules yt_dlp`);
3. baixa o ffmpeg **essentials** (gyan.dev) e copia `ffmpeg.exe` e `ffprobe.exe` para `ffmpeg\`;
4. baixa o `deno.exe` (o YouTube hoje exige um runtime de JavaScript, sem ele muitos vídeos falham ou vêm só em baixa qualidade);
5. monta `dist\Woni\` (Woni.exe + ffmpeg.exe + ffprobe.exe + deno.exe) e compacta em `dist\Woni.rar`. Sem o WinRAR instalado, gera `.zip` no lugar.

Para não incluir o deno (pacote ~40 MB menor, mas o YouTube pode falhar): `build.bat sem-deno`.

Se quiser usar arquivos seus do ffmpeg ou do deno, coloque-os na pasta `ffmpeg\` antes de rodar o script: ele só baixa o que estiver faltando.

A janela usa o WebView2, que já vem no Windows 10 e 11.

## Testar sem gerar o .exe

```
pip install -r requirements.txt
python baixador.py            :: abre a janela
python baixador.py --server   :: só o servidor, abra http://127.0.0.1:8765 no navegador
```

`--port 9000` muda a porta do modo `--server`.

## Quando um site parar de funcionar

O YouTube e outros sites mudam com frequência, e o yt-dlp dentro do .exe fica congelado na versão do build. Há dois caminhos:

- **Botão "atualizar yt-dlp"** (em Ajustes): baixa a versão oficial mais recente para `%LOCALAPPDATA%\Woni\yt-dlp.zip`. Feche e abra o programa: ele passa a usar essa versão (o rodapé dos ajustes mostra "atualizado"). Se a versão baixada não carregar, o programa volta sozinho para a embutida.
- **Gerar o .exe de novo**: rode `build.bat` outra vez. Ele atualiza o yt-dlp pelo pip antes de empacotar.

## Novidades do Android 1.11

- **O Python fica aberto**: antes, o app abria um Python novo (e carregava o yt-dlp de novo) para ler o link e outro
  para baixar, e isso sozinho levava alguns segundos no celular. Agora um Python (`assets/motor.py`) abre junto com o app,
  já com o yt-dlp e o extrator do YouTube carregados, e recebe os comandos pronto. Se ele não abrir ou cair, o app volta
  sozinho para o jeito antigo (youtubedl-android).

## Novidades da versão 2.7 (Android 1.10)

- **Download começa mais rápido**: o link começa a ser lido assim que é colado, compartilhado ou detectado na área de
  transferência. Ao clicar em Baixar (ou em Ver qualidades), o download usa essa leitura pronta em vez de abrir a página
  de novo. Se os endereços do vídeo tiverem expirado (mais de 20 minutos), o yt-dlp lê o link de novo sozinho.
- **Android guarda o cache do yt-dlp**: antes, a cada link ele baixava de novo o JavaScript do player do YouTube e
  resolvia o desafio dele no QuickJS. Agora isso fica guardado entre um link e outro.
- **Vídeos em pedaços** (HLS/DASH: X, Instagram, lives) baixam 4 pedaços de uma vez.

## Novidades da versão 2.0 (Android 1.8)

Saíram, no PC e no celular, os recursos que não funcionaram bem nos testes:

- **Telegram**: o download de posts e canais e o login da conta (Ajustes > Telegram). A biblioteca Telethon saiu do programa.
  O arquivo de sessão antigo (`%LOCALAPPDATA%\Woni\telegram.session`) não é mais usado e pode ser apagado.
- **Modo GIF**: os modos voltam a ser três (Auto, Áudio e Mudo). Um GIF antigo do histórico, em "Tentar de novo", baixa como vídeo normal.
- **Cortar um trecho** em "Adicionar link".
- **Legendas**: a escolha em "Adicionar link" e os ajustes de idioma e automáticas em Ajustes > Vídeo.
- A categoria **GIF** e a **Foto** (que só servia para as fotos do Telegram) saíram da barra lateral.

## Novidades da versão 1.9 (Android 1.7)

- **GIF só quando você escolhe**: os modos de download agora são quatro cartões com ícone (Auto, Áudio, Mudo e GIF),
  no PC e no celular. O ajuste escondido que convertia sozinho os GIFs do X em `.gif` saiu: agora um vídeo só vira GIF
  quando você escolhe o modo GIF.
- **GIF no celular**: o modo GIF também chegou ao Android e converte qualquer vídeo (até 480 px, 15 quadros por segundo,
  só os primeiros 30 s quando não há trecho).
- **Idioma numa barra que abre a lista**, no PC e no celular.
- **Ícones nítidos**: o `icone.ico` agora tem cada tamanho desenhado à parte (16 a 256 px, com uma versão mais grossa
  para 16, 20 e 24 px), em vez de versões reduzidas do de 256 px. A janela e a barra de tarefas usam esse arquivo, e o
  ícone perto do relógio é carregado já no tamanho da bandeja. No Android, o ícone virou adaptativo e em vetor.
  Os desenhos ficam em `arte/` (`icone.svg`, `icone-medio.svg` e `icone-pequeno.svg`).

## Novidades da versão 1.8

- Idiomas: português, inglês, espanhol, francês, alemão e italiano, no PC e no celular. O app abre no idioma
  do sistema; para trocar, vá em Ajustes > Aparência > Idioma.
- As traduções ficam em `idiomas.js` (uma linha por texto, com a frase em português como chave). O mesmo arquivo
  vai para o Android em `android/app/src/main/assets/idiomas.js`: ao mudar um, copie para o outro.
- As mensagens de erro que vêm dos sites continuam em português.

## Novidades das versões 1.6 e 1.7

- O programa agora se chama **Woni** (era Shark Downloader até a 1.5 e Woni Downloader na 1.6). O histórico, os ajustes e o login do
  Telegram continuam: na primeira vez que o Woni abre, a pasta de dados `%LOCALAPPDATA%\SharkDownloader` passa a se
  chamar `%LOCALAPPDATA%\Woni`, com tudo dentro.
- O instalador novo substitui a instalação antiga do Shark: tira a pasta e os atalhos antigos e cria os do Woni.
- Quem está na versão 1.5 precisa instalar a versão nova pelo `Woni-Setup.exe` uma vez, porque a 1.5 procura o
  arquivo com o nome antigo e não consegue se atualizar sozinha. Da 1.6 em diante, a atualização automática volta a funcionar.

## Novidades da versão 1.5

- Visual novo, mais moderno: lista em cartão flutuante, capas maiores, status em etiquetas coloridas e barra de progresso com degradê.
- Temas de cores: Oceano (padrão), Turquesa, Esmeralda, Pôr do sol, Rosa, Uva, Âmbar e Grafite.
- Aparência clara, escura, preta (fundo preto puro, bom para OLED) ou igual ao Windows.
- Troque pelo botão "Tema" no canto de baixo da barra lateral, ou em Ajustes > Aparência. A escolha fica salva.
- Modo GIF em "Adicionar link": transforma o vídeo de qualquer site em GIF (até 480 px, 15 quadros por segundo).
  Dá para escolher o trecho; sem trecho, vídeos com mais de 30 s viram GIF só dos primeiros 30 s.
  Antes, a conversão em GIF só acontecia com os GIFs animados do X.
- Instalador para Windows: cada release agora tem o `Woni-Setup.exe`. Ele instala sem pedir administrador
  (em `%LOCALAPPDATA%\Programs\Woni`), cria atalho no Menu Iniciar (e na área de trabalho, se quiser)
  e aparece em "Aplicativos instalados" para desinstalar. O `.zip` portátil continua existindo, e é por ele que o
  programa se atualiza sozinho. O instalador é gerado pelo `instalador.iss` (Inno Setup).

## Novidades da versão 1.4

- **Miniatura e título** de cada download na lista, assim que ele começa.
- **Escolher a qualidade por link**: em "Adicionar link", clique em **Ver qualidades deste link**. Aparecem a capa, o título, a duração e as qualidades disponíveis com o tamanho aproximado de cada uma. Se não escolher nada, vale a qualidade dos Ajustes.
- **Cortar um trecho**: em "Adicionar link", preencha "de" e "até" (por exemplo 1:20 até 2:45). O arquivo sai com "(trecho …)" no nome.
- **Legendas** (opcional): sem legenda, arquivo `.srt` separado ou embutida no vídeo. O idioma (português, inglês, espanhol, os dois ou todos) e o uso das automáticas ficam em Ajustes > Vídeo, e dá para trocar em cada download.
- **Capa e dados nas músicas**: no modo Áudio, o arquivo sai com capa, título e artista (mp3, m4a, opus e ogg). Desliga em Ajustes > Áudio.
- **Aviso do Windows** quando um download termina, e **ícone perto do relógio**: fechar a janela deixa o Woni rodando lá, com os downloads continuando. Clique no ícone para abrir e, com o botão direito, em Sair. As duas opções ficam em Ajustes > Outros.
- **Atualização do Woni**: ao abrir, o programa procura um release mais novo no GitHub e oferece **Atualizar e reabrir** (baixa o zip, troca os arquivos ao lado do .exe e reabre). Também há o botão "Procurar atualização" em Ajustes > Outros. Só funciona se os releases puderem ser baixados sem login (repositório público).
- **Vários de uma vez**:
  - Canal inteiro do Telegram: cole `https://t.me/nome_do_canal` e o Woni baixa as fotos e vídeos dos últimos posts (10 a 200, em Ajustes > Telegram). Sem login funciona com canais públicos; com login, também com os privados em que você está.
  - Playlists e perfis: "baixar a playlist inteira" agora tem um máximo de itens (10, 25, 50, 100 ou todos).
- **Limite de velocidade** por download (500 KB/s a 10 MB/s), em Ajustes > Outros.

## Novidades da versão 1.3

- **Login do Telegram** (Ajustes > Telegram): com a sua conta, o Woni baixa de canais e grupos privados (links `t.me/c/...`), em qualidade original e sem limite de tamanho. Canais públicos também passam a baixar pela conta.
  1. Em [my.telegram.org](https://my.telegram.org), entre com o seu número e abra **API development tools**. Crie um app (título "Woni", nome curto "woni", plataforma Desktop) e copie o **api_id** e o **api_hash**.
  2. No Woni, cole os dois, digite o telefone com o código do país e clique em **Enviar código**.
  3. Digite o código que chegou no Telegram (e a senha, se a conta tiver verificação em duas etapas).
  - A sessão fica em `%LOCALAPPDATA%\Woni\telegram.session`. Não compartilhe esse arquivo nem o api_hash. **Sair** encerra a sessão e apaga o arquivo.
  - Usa o [Telethon](https://github.com/LonamiWebs/Telethon) (com `cryptg` para baixar mais rápido).

## Novidades da versão 1.2

- **Telegram**: cole o link de um post de canal público (`https://t.me/canal/123`) e o programa baixa as fotos e os vídeos do post, inclusive álbuns. Com `?single` no fim do link, baixa só aquele item do álbum.
  - No modo Áudio ou Mudo, só os vídeos do post são baixados.
  - As fotos vêm no tamanho que o Telegram mostra na web (até cerca de 1280 px).
  - Não funciona com chats, grupos e canais privados (`t.me/c/...`), que exigem login com a conta do Telegram, nem com vídeos muito grandes, que o Telegram só libera no app.
- Nova categoria **Foto** na barra lateral.

## Novidades da versão 1.1

- A lista de downloads fica salva ao fechar o programa (`%LOCALAPPDATA%\Woni\historico.json`).
- Botão **Tentar de novo** para downloads com erro ou parados (ou dois cliques na linha).
- Erros comuns explicados em português; a mensagem original do yt-dlp aparece ao passar o mouse.
- Ao abrir, avisa se existe um yt-dlp mais novo, com botão para atualizar.
- Ao voltar para o programa com um link copiado, oferece baixar (dá para desligar em Ajustes > Outros).
- Arrastar um link para a janela abre o "Adicionar link".
- Ajuste de quantos downloads rodam ao mesmo tempo (1 a 5).
- Dois cliques num download concluído abrem o Explorer com o arquivo selecionado.
- Playlists mostram "item X de Y".
- Atalhos: Ctrl+N adiciona, Ctrl+V cola um link, Ctrl+A seleciona tudo, Delete remove da lista.
- O build do GitHub publica cada versão em **Releases**, que não expiram (o artifact da aba Actions some em 90 dias).

## Como funciona

- O backend é um `ThreadingHTTPServer` em `127.0.0.1`, numa porta livre (porta 0), numa thread. A janela do pywebview aponta para ele.
- Só aceita POST com header `Origin` igual ao próprio endereço.
- Até 3 downloads ao mesmo tempo. A interface consulta o progresso a cada 600 ms.
- No .exe, `index.html` é lido de `sys._MEIPASS` e a pasta do .exe entra no PATH, para achar ffmpeg, ffprobe e deno.
- Todos os subprocessos (inclusive os que o yt-dlp abre) usam `CREATE_NO_WINDOW`, sem janela preta piscando.
- Ajustes ficam no `localStorage` da janela.

### Modos

| modo | yt-dlp |
|---|---|
| auto | `bv*+ba/b`, `merge_output_format` `mp4/mkv` (ou o formato escolhido + `FFmpegVideoRemuxer`) |
| áudio | `ba/b` + `FFmpegExtractAudio` (ogg → vorbis, "melhor" = sem reconverter), qualidade = bitrate |
| mudo | `bv*/b` e depois `ffmpeg -c copy -an`; o arquivo leva " (mudo)" no nome |

`format_sort`: `res:<altura>` (exceto em "máx") + `vcodec:h264|av01|vp9`, e `acodec:aac` com h264. webm + h264 vira vp9.

Nome do arquivo: `%(title).150B [%(id)s].%(ext)s`, com `windowsfilenames`.
