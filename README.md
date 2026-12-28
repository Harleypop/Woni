<div align="center">

<img src="arte/icone.svg" width="96" alt="Ícone do Woni">

# Woni

**Baixe vídeos, músicas e fotos de centenas de sites em um app limpo e rápido, sem anúncios. Para Windows e Android.**

[![Release](https://img.shields.io/github/v/release/Harleypop/woni?label=Windows&color=1f6feb)](https://github.com/Harleypop/woni/releases/latest)
[![Android](https://img.shields.io/badge/Android-7.0%2B-34a853)](https://github.com/Harleypop/woni/releases)
[![yt-dlp](https://img.shields.io/badge/motor-yt--dlp-ff0000)](https://github.com/yt-dlp/yt-dlp)
![Idiomas](https://img.shields.io/badge/idiomas-6-8250df)

[Baixar para Windows](https://github.com/Harleypop/woni/releases/latest) · [Baixar para Android](https://github.com/Harleypop/woni/releases) · [Recursos](#recursos) · [Perguntas frequentes](#perguntas-frequentes)

<br>

<img src="arte/prints/principal.png" alt="Tela principal do Woni no Windows" width="100%">

</div>

## Por que o Woni

Os sites de download costumam vir cheios de anúncios e pop-ups, e as ferramentas de linha de comando assustam quem só quer salvar um vídeo. O Woni junta as duas coisas: por baixo usa o [yt-dlp](https://github.com/yt-dlp/yt-dlp), o mesmo motor usado pelos melhores downloaders de código aberto, e por cima tem uma interface que qualquer pessoa entende na primeira vez que abre.

Você cola um link, escolhe se quer o vídeo, só o áudio ou um GIF, e o arquivo vai para a sua pasta. Fica tudo no seu computador: sem conta, sem servidor no meio, sem rastreamento.

## Recursos

### Baixar

- **YouTube, Instagram, TikTok, X, Facebook, Pinterest, Reddit, Vimeo, Twitch** e [mais de mil sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md).
- **Telegram de verdade**: posts, álbuns e canais inteiros. Com login na sua conta, também canais e grupos privados, na qualidade original.
- **Quatro modos**: vídeo com áudio, só o áudio (MP3, M4A, Opus…), vídeo sem som, ou **GIF animado** de qualquer vídeo.
- **Escolha a qualidade de cada link**, do 144p ao 8K, vendo antes o tamanho de cada opção.
- **Corte um trecho** (por exemplo de 1:20 até 2:45) sem baixar o vídeo inteiro.
- **Legendas** em arquivo `.srt` separado ou embutidas no vídeo.
- **Playlists e perfis** inteiros, com limite de quantos itens baixar.
- **Músicas com capa, título e artista** já preenchidos.

### Organizar

- Lista com miniatura, progresso, velocidade e tempo restante de cada download.
- Filtros por tipo (vídeo, áudio, GIF, foto) e por status (em andamento, concluídos, com erro).
- Vários downloads ao mesmo tempo, com limite de velocidade se você quiser.
- Histórico salvo entre uma sessão e outra, e **Tentar de novo** quando algo falha.
- Erros explicados em linguagem simples, e não só a mensagem técnica.

<img src="arte/prints/adicionar-link.png" alt="Janela de adicionar link, com modo, legendas e trecho" width="100%">

### Do seu jeito

- **8 temas de cores** (Oceano, Turquesa, Esmeralda, Pôr do sol, Rosa, Uva, Âmbar e Grafite), cada um com aparência **clara, escura ou preta** (ótima para telas OLED), ou acompanhando o sistema.
- **6 idiomas**: português, inglês, espanhol, francês, alemão e italiano. O Woni abre no idioma do sistema.
- Fica perto do relógio do Windows e avisa quando um download termina.
- Percebe quando você copia um link e oferece baixar. Também dá para arrastar o link para a janela.

<img src="arte/prints/temas.png" alt="Quatro temas do Woni: Pôr do sol preto, Rosa escuro, Turquesa claro e Âmbar escuro" width="100%">

<img src="arte/prints/aparencia.png" alt="Ajustes de aparência, com temas e idiomas" width="100%">

## No celular

A versão para Android traz o essencial do Woni numa interface pensada para o toque: vídeo, áudio ou vídeo sem som, escolha de qualidade, legendas, trecho, posts e canais públicos do Telegram, e os mesmos temas e idiomas. No YouTube, no Instagram ou em qualquer outro app, toque em **Compartilhar** e escolha o Woni para começar o download na hora.

<img src="arte/prints/celular.png" alt="Woni no Android em três temas e na tela de ajustes" width="100%">

## Instalação

### Windows 10 e 11

1. Na [página de releases](https://github.com/Harleypop/woni/releases/latest), baixe o **`Woni-Setup.exe`**.
2. Abra e siga o instalador. Ele não pede senha de administrador e cria atalho no Menu Iniciar.

Prefere sem instalar? Baixe o **`Woni.zip`**, extraia e abra o `Woni.exe`. O ffmpeg já vem junto.

> Na primeira vez, o Windows pode mostrar "O Windows protegeu o computador". Isso acontece com programas que ainda não têm assinatura digital paga. Clique em **Mais informações** e depois em **Executar assim mesmo**.

### Android 7.0 ou mais novo

1. Na [página de releases](https://github.com/Harleypop/woni/releases), abra o release mais recente que começa com `android-v`.
2. Baixe o APK **`arm64-v8a`** (quase todos os celulares de 2017 para cá). Em aparelhos mais antigos, use o **`armeabi-v7a`**.
3. Abra o arquivo e permita a instalação de apps desta fonte quando o Android pedir.

Os arquivos ficam em `Download/Woni`.

## Sempre atualizado

Os sites mudam o tempo todo, e um downloader parado no tempo deixa de funcionar. Por isso o Woni:

- avisa quando sai uma versão nova do app e se atualiza com um clique;
- avisa quando sai uma versão nova do yt-dlp e a baixa sem precisar reinstalar nada.

## Perguntas frequentes

**É gratuito?**
Sim. Não tem anúncios, assinatura nem limite de downloads.

**Precisa criar conta?**
Não. O login do Telegram é opcional e serve só para baixar de canais privados. A sessão fica salva apenas no seu computador.

**Um vídeo deu erro. E agora?**
Primeiro, clique em **Tentar de novo**. Se o erro continuar, vá em Ajustes e atualize o yt-dlp: quase sempre o site mudou e a versão nova já resolve. Vídeos privados ou com restrição de idade podem exigir os cookies do navegador, que você ativa em Ajustes.

**Onde ficam meus ajustes e o histórico?**
No Windows, em `%LOCALAPPDATA%\Woni`. O desinstalador pergunta se você quer apagar essa pasta.

## Uso responsável

O Woni é uma ferramenta para salvar conteúdo que você tem o direito de baixar: seus próprios vídeos, material em domínio público ou com licença livre, ou uso pessoal permitido pela lei do seu país. Respeite os direitos autorais e os termos de uso de cada site.

## Para desenvolvedores

O Woni para Windows é feito em Python (yt-dlp, pywebview e ffmpeg), com a interface em HTML e CSS, e é empacotado com PyInstaller e Inno Setup. O app Android é feito em Kotlin, usando o [youtubedl-android](https://github.com/yausername/youtubedl-android). A cada push na `main`, o GitHub Actions gera e publica os dois.

Como gerar o .exe, rodar sem empacotar, a arquitetura e o histórico de versões estão no [LEIA-ME.md](LEIA-ME.md).

## Créditos

- [yt-dlp](https://github.com/yt-dlp/yt-dlp): o motor de download
- [FFmpeg](https://ffmpeg.org): conversão e junção de áudio e vídeo
- [pywebview](https://github.com/r0x0r/pywebview): a janela do app no Windows
- [Telethon](https://github.com/LonamiWebs/Telethon): integração com o Telegram
- [youtubedl-android](https://github.com/yausername/youtubedl-android): o yt-dlp no Android
- [Deno](https://deno.com): runtime de JavaScript exigido pelo YouTube
