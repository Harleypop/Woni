/* Woni: traduções da interface.
 * O texto em português escrito no index.html é a chave. Cada linha traz as traduções na ordem de IDIOMAS.
 * {0}, {1}... são partes que mudam (números, nomes). Um texto com " · " é traduzido em pedaços.
 * Este arquivo é o mesmo no PC (raiz do repositório) e no Android (android/app/src/main/assets/idiomas.js).
 */
(function () {
  var IDIOMAS = ["en", "es", "fr", "de", "it"];
  var NOMES = { pt: "Português", en: "English", es: "Español", fr: "Français", de: "Deutsch", it: "Italiano" };

  var T = {
    // ---------- barra lateral, barra de ferramentas e lista
    "vídeos, músicas e fotos": ["videos, music and photos", "videos, música y fotos", "vidéos, musique et photos", "Videos, Musik und Fotos", "video, musica e foto"],
    "Biblioteca": ["Library", "Biblioteca", "Bibliothèque", "Bibliothek", "Libreria"],
    "Status": ["Status", "Estado", "Statut", "Status", "Stato"],
    "Todos": ["All", "Todos", "Tous", "Alle", "Tutti"],
    "Vídeo": ["Video", "Vídeo", "Vidéo", "Video", "Video"],
    "Áudio": ["Audio", "Audio", "Audio", "Audio", "Audio"],
    "Mudo": ["Muted", "Sin sonido", "Muet", "Stumm", "Muto"],
    "GIF": ["GIF", "GIF", "GIF", "GIF", "GIF"],
    "Foto": ["Photo", "Foto", "Photo", "Foto", "Foto"],
    "Em andamento": ["In progress", "En curso", "En cours", "Läuft", "In corso"],
    "Concluídos": ["Completed", "Completados", "Terminés", "Fertig", "Completati"],
    "Com erro": ["Failed", "Con error", "En erreur", "Fehlgeschlagen", "Con errore"],
    "Tema": ["Theme", "Tema", "Thème", "Design", "Tema"],
    "Trocar as cores do programa": ["Change the app colors", "Cambiar los colores del programa", "Changer les couleurs du programme", "Farben des Programms ändern", "Cambia i colori del programma"],
    "Adicionar link": ["Add link", "Añadir enlace", "Ajouter un lien", "Link hinzufügen", "Aggiungi link"],
    "Adicionar link (Ctrl+N)": ["Add link (Ctrl+N)", "Añadir enlace (Ctrl+N)", "Ajouter un lien (Ctrl+N)", "Link hinzufügen (Strg+N)", "Aggiungi link (Ctrl+N)"],
    "Parar": ["Stop", "Detener", "Arrêter", "Stoppen", "Ferma"],
    "Parar os selecionados": ["Stop the selected ones", "Detener los seleccionados", "Arrêter la sélection", "Ausgewählte stoppen", "Ferma i selezionati"],
    "Parar todos": ["Stop all", "Detener todos", "Tout arrêter", "Alle stoppen", "Ferma tutti"],
    "Tentar de novo": ["Retry", "Reintentar", "Réessayer", "Erneut versuchen", "Riprova"],
    "Tenta de novo os selecionados que deram erro ou foram parados": ["Retries the selected downloads that failed or were stopped", "Reintenta los seleccionados que fallaron o se detuvieron", "Relance les téléchargements sélectionnés en erreur ou arrêtés", "Versucht ausgewählte fehlgeschlagene oder gestoppte Downloads erneut", "Riprova i selezionati che hanno dato errore o sono stati fermati"],
    "Abrir pasta": ["Open folder", "Abrir carpeta", "Ouvrir le dossier", "Ordner öffnen", "Apri cartella"],
    "Abrir a pasta dos downloads": ["Open the downloads folder", "Abrir la carpeta de descargas", "Ouvrir le dossier des téléchargements", "Download-Ordner öffnen", "Apri la cartella dei download"],
    "Remover": ["Remove", "Quitar", "Retirer", "Entfernen", "Rimuovi"],
    "Remove da lista os selecionados (os arquivos continuam na pasta)": ["Removes the selected items from the list (the files stay in the folder)", "Quita los seleccionados de la lista (los archivos siguen en la carpeta)", "Retire la sélection de la liste (les fichiers restent dans le dossier)", "Entfernt die Auswahl aus der Liste (die Dateien bleiben im Ordner)", "Rimuove i selezionati dall'elenco (i file restano nella cartella)"],
    "Ajustes": ["Settings", "Ajustes", "Réglages", "Einstellungen", "Impostazioni"],
    "Buscar na lista": ["Search the list", "Buscar en la lista", "Rechercher dans la liste", "Liste durchsuchen", "Cerca nell'elenco"],
    "Selecionar todos": ["Select all", "Seleccionar todos", "Tout sélectionner", "Alle auswählen", "Seleziona tutti"],
    "Nome": ["Name", "Nombre", "Nom", "Name", "Nome"],
    "Tamanho": ["Size", "Tamaño", "Taille", "Größe", "Dimensione"],
    "Velocidade": ["Speed", "Velocidad", "Vitesse", "Geschwindigkeit", "Velocità"],
    "Tempo restante": ["Time left", "Tiempo restante", "Temps restant", "Restzeit", "Tempo rimanente"],
    "Adicionado": ["Added", "Añadido", "Ajouté", "Hinzugefügt", "Aggiunto"],
    "Nenhum download ainda": ["No downloads yet", "Aún no hay descargas", "Aucun téléchargement pour l'instant", "Noch keine Downloads", "Ancora nessun download"],
    "Clique em": ["Click", "Haz clic en", "Cliquez sur", "Klicke auf", "Fai clic su"],
    "ou aperte": ["or press", "o pulsa", "ou appuyez sur", "oder drücke", "oppure premi"],
    "aqui com um link copiado.": ["here with a copied link.", "aquí con un enlace copiado.", "ici avec un lien copié.", "hier mit einem kopierten Link.", "qui con un link copiato."],
    "Ctrl": ["Ctrl", "Ctrl", "Ctrl", "Strg", "Ctrl"],
    "Link copiado:": ["Copied link:", "Enlace copiado:", "Lien copié :", "Kopierter Link:", "Link copiato:"],
    "Escolher modo": ["Choose mode", "Elegir modo", "Choisir le mode", "Modus wählen", "Scegli modalità"],
    "Ignorar": ["Ignore", "Ignorar", "Ignorer", "Ignorieren", "Ignora"],
    "Fechar": ["Close", "Cerrar", "Fermer", "Schließen", "Chiudi"],
    "Atualizar e reabrir": ["Update and reopen", "Actualizar y reabrir", "Mettre à jour et rouvrir", "Aktualisieren und neu öffnen", "Aggiorna e riapri"],
    "Atualizar agora": ["Update now", "Actualizar ahora", "Mettre à jour", "Jetzt aktualisieren", "Aggiorna ora"],
    "Solte um link de vídeo": ["Drop a video link", "Suelta un enlace de vídeo", "Déposez un lien vidéo", "Videolink hier ablegen", "Rilascia un link video"],

    // ---------- status e tempos
    "Concluído": ["Completed", "Completado", "Terminé", "Fertig", "Completato"],
    "Erro": ["Error", "Error", "Erreur", "Fehler", "Errore"],
    "Parado": ["Stopped", "Detenido", "Arrêté", "Gestoppt", "Fermato"],
    "Na fila": ["Queued", "En cola", "En attente", "In der Warteschlange", "In coda"],
    "Na fila…": ["Queued…", "En cola…", "En attente…", "In der Warteschlange…", "In coda…"],
    "Processando…": ["Processing…", "Procesando…", "Traitement…", "Wird verarbeitet…", "Elaborazione…"],
    "Baixando…": ["Downloading…", "Descargando…", "Téléchargement…", "Wird geladen…", "Download in corso…"],
    "{#0}% Baixando": ["{0}% Downloading", "{0}% Descargando", "{0}% Téléchargement", "{0}% Wird geladen", "{0}% Download"],
    "{#0}% de {1}": ["{0}% of {1}", "{0}% de {1}", "{0}% sur {1}", "{0}% von {1}", "{0}% di {1}"],
    "✓ Salvo": ["✓ Saved", "✓ Guardado", "✓ Enregistré", "✓ Gespeichert", "✓ Salvato"],
    "toque para tentar de novo": ["tap to retry", "toca para reintentar", "touchez pour réessayer", "zum Wiederholen tippen", "tocca per riprovare"],
    "{#0} segundos atrás": ["{0} seconds ago", "hace {0} segundos", "il y a {0} secondes", "vor {0} Sekunden", "{0} secondi fa"],
    "1 minuto atrás": ["1 minute ago", "hace 1 minuto", "il y a 1 minute", "vor 1 Minute", "1 minuto fa"],
    "{#0} minutos atrás": ["{0} minutes ago", "hace {0} minutos", "il y a {0} minutes", "vor {0} Minuten", "{0} minuti fa"],
    "1 hora atrás": ["1 hour ago", "hace 1 hora", "il y a 1 heure", "vor 1 Stunde", "1 ora fa"],
    "{#0} horas atrás": ["{0} hours ago", "hace {0} horas", "il y a {0} heures", "vor {0} Stunden", "{0} ore fa"],
    "1 item": ["1 item", "1 elemento", "1 élément", "1 Eintrag", "1 elemento"],
    "{#0} itens": ["{0} items", "{0} elementos", "{0} éléments", "{0} Einträge", "{0} elementi"],
    "1 selecionado": ["1 selected", "1 seleccionado", "1 sélectionné", "1 ausgewählt", "1 selezionato"],
    "{#0} selecionados": ["{0} selected", "{0} seleccionados", "{0} sélectionnés", "{0} ausgewählt", "{0} selezionati"],
    "{#0} baixando": ["{0} downloading", "{0} descargando", "{0} en cours", "{0} werden geladen", "{0} in download"],
    "{#0} arquivos": ["{0} files", "{0} archivos", "{0} fichiers", "{0} Dateien", "{0} file"],
    "{#0} de {#1}": ["{0} of {1}", "{0} de {1}", "{0} sur {1}", "{0} von {1}", "{0} di {1}"],
    "trecho": ["clip", "fragmento", "extrait", "Ausschnitt", "spezzone"],
    "auto": ["auto", "auto", "auto", "auto", "auto"],
    "áudio": ["audio", "audio", "audio", "Audio", "audio"],
    "vídeo": ["video", "vídeo", "vidéo", "Video", "video"],
    "mudo": ["muted", "sin sonido", "muet", "stumm", "muto"],
    "gif": ["gif", "gif", "gif", "GIF", "gif"],

    // ---------- janela Adicionar link
    "Link": ["Link", "Enlace", "Lien", "Link", "Link"],
    "cole o link aqui": ["paste the link here", "pega el enlace aquí", "collez le lien ici", "Link hier einfügen", "incolla il link qui"],
    "Colar": ["Paste", "Pegar", "Coller", "Einfügen", "Incolla"],
    "YouTube, Instagram, TikTok, X, Telegram (posts, álbuns e canais inteiros), Pinterest e muitos outros sites.": ["YouTube, Instagram, TikTok, X, Telegram (posts, albums and whole channels), Pinterest and many other sites.", "YouTube, Instagram, TikTok, X, Telegram (publicaciones, álbumes y canales enteros), Pinterest y muchos otros sitios.", "YouTube, Instagram, TikTok, X, Telegram (publications, albums et chaînes entières), Pinterest et bien d'autres sites.", "YouTube, Instagram, TikTok, X, Telegram (Beiträge, Alben und ganze Kanäle), Pinterest und viele andere Seiten.", "YouTube, Instagram, TikTok, X, Telegram (post, album e canali interi), Pinterest e molti altri siti."],
    "Qualidade": ["Quality", "Calidad", "Qualité", "Qualität", "Qualità"],
    "Ver qualidades deste link": ["See this link's qualities", "Ver calidades de este enlace", "Voir les qualités de ce lien", "Qualitäten dieses Links anzeigen", "Vedi le qualità di questo link"],
    "Ver qualidades": ["See qualities", "Ver calidades", "Voir les qualités", "Qualitäten anzeigen", "Vedi qualità"],
    "Lendo o link…": ["Reading the link…", "Leyendo el enlace…", "Lecture du lien…", "Link wird gelesen…", "Lettura del link…"],
    "Usa a qualidade dos Ajustes. Clique em \"Ver qualidades\" para escolher com o tamanho de cada uma.": ["Uses the quality from Settings. Click \"See qualities\" to pick one and see each size.", "Usa la calidad de Ajustes. Haz clic en \"Ver calidades\" para elegir viendo el tamaño de cada una.", "Utilise la qualité des Réglages. Cliquez sur « Voir les qualités » pour choisir en voyant la taille de chacune.", "Verwendet die Qualität aus den Einstellungen. Klicke auf „Qualitäten anzeigen“, um mit Größenangabe zu wählen.", "Usa la qualità delle Impostazioni. Fai clic su \"Vedi qualità\" per scegliere vedendo la dimensione di ciascuna."],
    "padrão dos Ajustes": ["Settings default", "predeterminada de Ajustes", "par défaut des Réglages", "Standard aus Einstellungen", "predefinita delle Impostazioni"],
    "Os tamanhos são aproximados.": ["Sizes are approximate.", "Los tamaños son aproximados.", "Les tailles sont approximatives.", "Die Größen sind ungefähr.", "Le dimensioni sono approssimative."],
    "O site não informou as qualidades: vai a dos Ajustes.": ["The site didn't list its qualities: the one from Settings will be used.", "El sitio no informó las calidades: se usará la de Ajustes.", "Le site n'a pas indiqué les qualités : celle des Réglages sera utilisée.", "Die Seite nennt keine Qualitäten: es wird die aus den Einstellungen verwendet.", "Il sito non indica le qualità: verrà usata quella delle Impostazioni."],
    "No Telegram, o Woni baixa sempre a melhor qualidade disponível.": ["On Telegram, Woni always downloads the best quality available.", "En Telegram, Woni siempre descarga la mejor calidad disponible.", "Sur Telegram, Woni télécharge toujours la meilleure qualité disponible.", "Bei Telegram lädt Woni immer die beste verfügbare Qualität.", "Su Telegram, Woni scarica sempre la migliore qualità disponibile."],
    "É uma playlist com {#0} itens: usa a qualidade dos Ajustes em todos.": ["It's a playlist with {0} items: the quality from Settings is used for all.", "Es una playlist con {0} elementos: se usa la calidad de Ajustes en todos.", "C'est une playlist de {0} éléments : la qualité des Réglages s'applique à tous.", "Es ist eine Playlist mit {0} Einträgen: für alle gilt die Qualität aus den Einstellungen.", "È una playlist con {0} elementi: per tutti si usa la qualità delle Impostazioni."],
    "Cole um link primeiro": ["Paste a link first", "Pega un enlace primero", "Collez d'abord un lien", "Füge zuerst einen Link ein", "Incolla prima un link"],
    "Não deu para ler o link.": ["Couldn't read the link.", "No se pudo leer el enlace.", "Impossible de lire le lien.", "Der Link konnte nicht gelesen werden.", "Impossibile leggere il link."],
    "Modo": ["Mode", "Modo", "Mode", "Modus", "Modalità"],
    "vídeo + áudio": ["video + audio", "vídeo + audio", "vidéo + audio", "Video + Audio", "video + audio"],
    "só o som": ["sound only", "solo el sonido", "son seul", "nur Ton", "solo audio"],
    "vídeo sem som": ["no sound", "solo imagen", "sans le son", "ohne Ton", "senza audio"],
    "animado": ["animated", "animado", "animé", "animiert", "animata"],
    "Transforma o vídeo em GIF. Para escolher o trecho, toque em \"Legenda e trecho\"; sem trecho, vídeos com mais de 30 s viram GIF só dos primeiros 30 s.": ["Turns the video into a GIF. To pick a clip, tap \"Subtitles and clip\"; without a clip, videos longer than 30 s become a GIF of the first 30 s only.", "Convierte el vídeo en GIF. Para elegir el fragmento, toca \"Subtítulos y fragmento\"; sin fragmento, los vídeos de más de 30 s se convierten en GIF solo de los primeros 30 s.", "Transforme la vidéo en GIF. Pour choisir l'extrait, touchez « Sous-titres et extrait » ; sans extrait, les vidéos de plus de 30 s deviennent un GIF des 30 premières secondes.", "Macht aus dem Video ein GIF. Für einen Ausschnitt tippe auf „Untertitel und Ausschnitt“; ohne Ausschnitt werden bei Videos über 30 s nur die ersten 30 s zum GIF.", "Trasforma il video in GIF. Per scegliere lo spezzone, tocca \"Sottotitoli e spezzone\"; senza spezzone, i video oltre 30 s diventano GIF solo dei primi 30 s."],
    "Auto (vídeo + áudio)": ["Auto (video + audio)", "Auto (vídeo + audio)", "Auto (vidéo + audio)", "Auto (Video + Audio)", "Auto (video + audio)"],
    "Áudio (só o som)": ["Audio (sound only)", "Audio (solo el sonido)", "Audio (son seulement)", "Audio (nur Ton)", "Audio (solo il suono)"],
    "Mudo (vídeo sem som)": ["Muted (video without sound)", "Sin sonido (vídeo sin audio)", "Muet (vidéo sans son)", "Stumm (Video ohne Ton)", "Muto (video senza audio)"],
    "GIF (animado)": ["GIF (animated)", "GIF (animado)", "GIF (animé)", "GIF (animiert)", "GIF (animata)"],
    "Transforma o vídeo em GIF (até 480 px, 15 quadros por segundo). Escolha um trecho abaixo; sem trecho, vídeos com mais de 30 s viram GIF só dos primeiros 30 s.": ["Turns the video into a GIF (up to 480 px, 15 frames per second). Pick a clip below; without one, videos longer than 30 s become a GIF of the first 30 s only.", "Convierte el vídeo en GIF (hasta 480 px, 15 fotogramas por segundo). Elige un fragmento abajo; sin fragmento, los vídeos de más de 30 s se convierten en GIF solo de los primeros 30 s.", "Transforme la vidéo en GIF (jusqu'à 480 px, 15 images par seconde). Choisissez un extrait ci-dessous ; sans extrait, les vidéos de plus de 30 s deviennent un GIF des 30 premières secondes.", "Macht aus dem Video ein GIF (bis 480 px, 15 Bilder pro Sekunde). Wähle unten einen Ausschnitt; ohne Ausschnitt werden bei Videos über 30 s nur die ersten 30 s zum GIF.", "Trasforma il video in GIF (fino a 480 px, 15 fotogrammi al secondo). Scegli uno spezzone qui sotto; senza, i video oltre 30 s diventano una GIF solo dei primi 30 s."],
    "Legendas": ["Subtitles", "Subtítulos", "Sous-titres", "Untertitel", "Sottotitoli"],
    "sem legenda": ["none", "ninguna", "aucun", "keine", "nessuno"],
    "arquivo .srt separado": ["separate .srt file", "archivo .srt aparte", "fichier .srt séparé", "separate .srt-Datei", "file .srt separato"],
    "embutir no vídeo": ["embed in the video", "incrustar en el vídeo", "intégrer à la vidéo", "ins Video einbetten", "incorpora nel video"],
    "Cortar um trecho (opcional)": ["Cut a clip (optional)", "Cortar un fragmento (opcional)", "Couper un extrait (facultatif)", "Ausschnitt schneiden (optional)", "Taglia uno spezzone (facoltativo)"],
    "de": ["from", "de", "de", "von", "da"],
    "até": ["to", "hasta", "à", "bis", "a"],
    "fim": ["end", "fin", "fin", "Ende", "fine"],
    "Em minutos:segundos, por exemplo 1:20 até 2:45. Deixe vazio para baixar tudo.": ["In minutes:seconds, for example 1:20 to 2:45. Leave empty to download everything.", "En minutos:segundos, por ejemplo 1:20 hasta 2:45. Déjalo vacío para descargar todo.", "En minutes:secondes, par exemple 1:20 à 2:45. Laissez vide pour tout télécharger.", "In Minuten:Sekunden, zum Beispiel 1:20 bis 2:45. Leer lassen, um alles zu laden.", "In minuti:secondi, per esempio da 1:20 a 2:45. Lascia vuoto per scaricare tutto."],
    "Em minutos:segundos, por exemplo 1:20 até 2:45. Vazio baixa tudo.": ["In minutes:seconds, for example 1:20 to 2:45. Empty downloads everything.", "En minutos:segundos, por ejemplo 1:20 hasta 2:45. Vacío descarga todo.", "En minutes:secondes, par exemple 1:20 à 2:45. Vide = tout.", "In Minuten:Sekunden, z. B. 1:20 bis 2:45. Leer lädt alles.", "In minuti:secondi, per esempio da 1:20 a 2:45. Vuoto scarica tutto."],
    "Cancelar": ["Cancel", "Cancelar", "Annuler", "Abbrechen", "Annulla"],
    "Baixar": ["Download", "Descargar", "Télécharger", "Herunterladen", "Scarica"],
    "Download adicionado": ["Download added", "Descarga añadida", "Téléchargement ajouté", "Download hinzugefügt", "Download aggiunto"],
    "Área de transferência vazia": ["Clipboard is empty", "El portapapeles está vacío", "Le presse-papiers est vide", "Die Zwischenablage ist leer", "Gli appunti sono vuoti"],
    "Mude em Ajustes.": ["Change it in Settings.", "Cámbialo en Ajustes.", "Modifiable dans les Réglages.", "Änderbar in den Einstellungen.", "Puoi cambiarlo nelle Impostazioni."],
    "Vídeo: {0}, {1}, formato {2}.": ["Video: {0}, {1}, {2} format.", "Vídeo: {0}, {1}, formato {2}.", "Vidéo : {0}, {1}, format {2}.", "Video: {0}, {1}, Format {2}.", "Video: {0}, {1}, formato {2}."],
    "Vídeo: {0}, {1}, formato {2}. Mude em Ajustes.": ["Video: {0}, {1}, {2} format. Change it in Settings.", "Vídeo: {0}, {1}, formato {2}. Cámbialo en Ajustes.", "Vidéo : {0}, {1}, format {2}. Modifiable dans les Réglages.", "Video: {0}, {1}, Format {2}. Änderbar in den Einstellungen.", "Video: {0}, {1}, formato {2}. Puoi cambiarlo nelle Impostazioni."],
    "Áudio: {0}. Mude em Ajustes.": ["Audio: {0}. Change it in Settings.", "Audio: {0}. Cámbialo en Ajustes.", "Audio : {0}. Modifiable dans les Réglages.", "Audio: {0}. Änderbar in den Einstellungen.", "Audio: {0}. Puoi cambiarlo nelle Impostazioni."],
    "GIF: até 480 px, 15 quadros por segundo.": ["GIF: up to 480 px, 15 frames per second.", "GIF: hasta 480 px, 15 fotogramas por segundo.", "GIF : jusqu'à 480 px, 15 images par seconde.", "GIF: bis 480 px, 15 Bilder pro Sekunde.", "GIF: fino a 480 px, 15 fotogrammi al secondo."],

    // ---------- Ajustes: abas e aparência
    "Aparência": ["Appearance", "Apariencia", "Apparence", "Darstellung", "Aspetto"],
    "Outros": ["Other", "Otros", "Autres", "Sonstiges", "Altro"],
    "Telegram": ["Telegram", "Telegram", "Telegram", "Telegram", "Telegram"],
    "Pronto": ["Done", "Listo", "Terminé", "Fertig", "Fatto"],
    "Idioma": ["Language", "Idioma", "Langue", "Sprache", "Lingua"],
    "Igual ao sistema": ["Same as system", "Igual que el sistema", "Comme le système", "Wie das System", "Come il sistema"],
    "Cor do tema": ["Theme color", "Color del tema", "Couleur du thème", "Designfarbe", "Colore del tema"],
    "Oceano": ["Ocean", "Océano", "Océan", "Ozean", "Oceano"],
    "Turquesa": ["Turquoise", "Turquesa", "Turquoise", "Türkis", "Turchese"],
    "Esmeralda": ["Emerald", "Esmeralda", "Émeraude", "Smaragd", "Smeraldo"],
    "Pôr do sol": ["Sunset", "Atardecer", "Crépuscule", "Abendrot", "Tramonto"],
    "Rosa": ["Pink", "Rosa", "Rose", "Rosa", "Rosa"],
    "Uva": ["Grape", "Uva", "Raisin", "Traube", "Uva"],
    "Âmbar": ["Amber", "Ámbar", "Ambre", "Bernstein", "Ambra"],
    "Grafite": ["Graphite", "Grafito", "Graphite", "Graphit", "Grafite"],
    "Igual ao Windows": ["System", "Sistema", "Système", "System", "Sistema"],
    "igual ao Windows": ["same as Windows", "igual que Windows", "comme Windows", "wie Windows", "come Windows"],
    "Do celular": ["Auto", "Auto", "Auto", "Auto", "Auto"],
    "Clara": ["Light", "Clara", "Claire", "Hell", "Chiara"],
    "clara": ["light", "clara", "claire", "hell", "chiara"],
    "Escura": ["Dark", "Oscura", "Sombre", "Dunkel", "Scura"],
    "escura": ["dark", "oscura", "sombre", "dunkel", "scura"],
    "Preta": ["Black", "Negra", "Noire", "Schwarz", "Nera"],
    "preta": ["black", "negra", "noire", "schwarz", "nera"],
    "\"Preta\" usa fundo preto puro, bom para telas OLED e para usar à noite.": ["\"Black\" uses a pure black background, good for OLED screens and for night use.", "\"Negra\" usa fondo negro puro, ideal para pantallas OLED y para usar de noche.", "« Noire » utilise un fond noir pur, idéal pour les écrans OLED et la nuit.", "„Schwarz“ nutzt reines Schwarz, gut für OLED-Bildschirme und nachts.", "\"Nera\" usa uno sfondo nero puro, ottimo per schermi OLED e di notte."],

    // ---------- Ajustes: vídeo
    "Se não existir, pega a mais próxima abaixo.": ["If it doesn't exist, the closest one below is used.", "Si no existe, se usa la más cercana por debajo.", "Si elle n'existe pas, la plus proche en dessous est utilisée.", "Wenn nicht vorhanden, wird die nächstniedrigere genommen.", "Se non esiste, si usa la più vicina inferiore."],
    "máx": ["max", "máx", "max", "max", "max"],
    "Codec preferido": ["Preferred codec", "Códec preferido", "Codec préféré", "Bevorzugter Codec", "Codec preferito"],
    "h264 toca em qualquer lugar; av1 e vp9 costumam ter mais qualidade por MB.": ["h264 plays everywhere; av1 and vp9 usually give more quality per MB.", "h264 se reproduce en cualquier sitio; av1 y vp9 suelen dar más calidad por MB.", "h264 se lit partout ; av1 et vp9 offrent souvent plus de qualité par Mo.", "h264 läuft überall; av1 und vp9 bieten meist mehr Qualität pro MB.", "h264 si riproduce ovunque; av1 e vp9 di solito danno più qualità per MB."],
    "h264 toca em qualquer celular; av1 e vp9 ocupam menos espaço.": ["h264 plays on any phone; av1 and vp9 take less space.", "h264 se reproduce en cualquier teléfono; av1 y vp9 ocupan menos espacio.", "h264 se lit sur tous les téléphones ; av1 et vp9 prennent moins de place.", "h264 läuft auf jedem Handy; av1 und vp9 brauchen weniger Platz.", "h264 si riproduce su qualsiasi telefono; av1 e vp9 occupano meno spazio."],
    "Formato do arquivo": ["File format", "Formato del archivo", "Format du fichier", "Dateiformat", "Formato del file"],
    "webm não aceita h264: nesse caso o codec vira vp9.": ["webm doesn't support h264: in that case the codec becomes vp9.", "webm no admite h264: en ese caso el códec pasa a vp9.", "webm n'accepte pas h264 : le codec devient alors vp9.", "webm unterstützt kein h264: dann wird vp9 verwendet.", "webm non supporta h264: in quel caso il codec diventa vp9."],
    "Legendas (padrão)": ["Subtitles (default)", "Subtítulos (predeterminado)", "Sous-titres (par défaut)", "Untertitel (Standard)", "Sottotitoli (predefinito)"],
    "arquivo .srt": [".srt file", "archivo .srt", "fichier .srt", ".srt-Datei", "file .srt"],
    "Dá para trocar em cada download, na janela \"Adicionar link\".": ["You can change it for each download in the \"Add link\" window.", "Se puede cambiar en cada descarga, en la ventana \"Añadir enlace\".", "Modifiable pour chaque téléchargement, dans la fenêtre « Ajouter un lien ».", "Pro Download änderbar, im Fenster „Link hinzufügen“.", "Si può cambiare per ogni download, nella finestra \"Aggiungi link\"."],
    "Dá para trocar em cada download, em \"Legenda e trecho\".": ["You can change it for each download, in \"Subtitles and clip\".", "Se puede cambiar en cada descarga, en \"Subtítulos y fragmento\".", "Modifiable pour chaque téléchargement, dans « Sous-titres et extrait ».", "Pro Download änderbar, unter „Untertitel und Ausschnitt“.", "Si può cambiare per ogni download, in \"Sottotitoli e spezzone\"."],
    "Idioma da legenda": ["Subtitle language", "Idioma de los subtítulos", "Langue des sous-titres", "Untertitelsprache", "Lingua dei sottotitoli"],
    "português": ["Portuguese", "portugués", "portugais", "Portugiesisch", "portoghese"],
    "inglês": ["English", "inglés", "anglais", "Englisch", "inglese"],
    "espanhol": ["Spanish", "español", "espagnol", "Spanisch", "spagnolo"],
    "português e inglês": ["Portuguese and English", "portugués e inglés", "portugais et anglais", "Portugiesisch und Englisch", "portoghese e inglese"],
    "pt e en": ["pt and en", "pt y en", "pt et en", "pt und en", "pt e en"],
    "todos": ["all", "todos", "tous", "alle", "tutti"],
    "Legendas automáticas": ["Automatic subtitles", "Subtítulos automáticos", "Sous-titres automatiques", "Automatische Untertitel", "Sottotitoli automatici"],
    "usar se faltar": ["if missing", "si falta", "si absents", "falls fehlend", "se mancano"],
    "usar se não houver outra": ["use if there's no other", "usar si no hay otros", "utiliser s'il n'y en a pas d'autres", "verwenden, wenn keine anderen da sind", "usa se non ce ne sono altri"],
    "só legendas feitas por pessoas": ["only human-made subtitles", "solo subtítulos hechos por personas", "seulement les sous-titres faits par des humains", "nur von Menschen erstellte Untertitel", "solo sottotitoli fatti da persone"],
    "só feitas por pessoas": ["human-made only", "solo humanas", "faits par des humains", "nur von Menschen", "solo fatti da persone"],
    "As automáticas são geradas pelo site (no YouTube, quase todo vídeo tem).": ["Automatic ones are generated by the site (almost every YouTube video has them).", "Los automáticos los genera el sitio (en YouTube, casi todos los vídeos los tienen).", "Les automatiques sont générés par le site (presque toutes les vidéos YouTube en ont).", "Automatische erzeugt die Seite selbst (bei YouTube hat sie fast jedes Video).", "Quelli automatici sono generati dal sito (su YouTube quasi ogni video li ha)."],

    // ---------- Ajustes: áudio
    "Formato": ["Format", "Formato", "Format", "Format", "Formato"],
    "melhor": ["best", "mejor", "meilleur", "beste", "migliore"],
    "\"melhor\" salva o áudio original, sem reconverter.": ["\"best\" saves the original audio, without converting.", "\"mejor\" guarda el audio original, sin reconvertir.", "« meilleur » garde l'audio d'origine, sans conversion.", "„beste“ speichert den Originalton ohne Umwandlung.", "\"migliore\" salva l'audio originale, senza riconvertire."],
    "Bitrate": ["Bitrate", "Tasa de bits", "Débit", "Bitrate", "Bitrate"],
    "Capa e dados na música": ["Cover and song info", "Portada y datos en la canción", "Pochette et infos dans le morceau", "Cover und Infos im Song", "Copertina e dati nel brano"],
    "sim": ["yes", "sí", "oui", "ja", "sì"],
    "não": ["no", "no", "non", "nein", "no"],
    "Coloca a capa, o título e o artista dentro do arquivo (mp3, m4a, opus e ogg).": ["Puts the cover, title and artist inside the file (mp3, m4a, opus and ogg).", "Pone la portada, el título y el artista dentro del archivo (mp3, m4a, opus y ogg).", "Ajoute la pochette, le titre et l'artiste dans le fichier (mp3, m4a, opus et ogg).", "Schreibt Cover, Titel und Interpret in die Datei (mp3, m4a, opus und ogg).", "Inserisce copertina, titolo e artista nel file (mp3, m4a, opus e ogg)."],
    "Coloca o título e o artista no arquivo, e a capa no mp3 e no m4a.": ["Puts the title and artist in the file, and the cover in mp3 and m4a.", "Pone el título y el artista en el archivo, y la portada en mp3 y m4a.", "Ajoute le titre et l'artiste au fichier, et la pochette en mp3 et m4a.", "Schreibt Titel und Interpret in die Datei und das Cover in mp3 und m4a.", "Inserisce titolo e artista nel file, e la copertina in mp3 e m4a."],

    // ---------- Ajustes: outros
    "Pasta de destino": ["Destination folder", "Carpeta de destino", "Dossier de destination", "Zielordner", "Cartella di destinazione"],
    "Escolher": ["Choose", "Elegir", "Choisir", "Wählen", "Scegli"],
    "Digite o caminho da pasta": ["Type the folder path", "Escribe la ruta de la carpeta", "Saisissez le chemin du dossier", "Gib den Ordnerpfad ein", "Scrivi il percorso della cartella"],
    "GIFs do Twitter/X": ["Twitter/X GIFs", "GIFs de Twitter/X", "GIF de Twitter/X", "GIFs von Twitter/X", "GIF di Twitter/X"],
    "GIFs do Twitter/X (no modo Auto)": ["Twitter/X GIFs (in Auto mode)", "GIFs de Twitter/X (en modo Auto)", "GIF de Twitter/X (en mode Auto)", "GIFs von Twitter/X (im Auto-Modus)", "GIF di Twitter/X (in modalità Auto)"],
    "converter em .gif": ["convert to .gif", "convertir a .gif", "convertir en .gif", "in .gif umwandeln", "converti in .gif"],
    "manter vídeo": ["keep video", "mantener vídeo", "garder la vidéo", "Video behalten", "mantieni video"],
    "Só para os GIFs animados do X. Para transformar qualquer vídeo em GIF, escolha o modo GIF em \"Adicionar link\".": ["Only for X animated GIFs. To turn any video into a GIF, pick the GIF mode in \"Add link\".", "Solo para los GIFs animados de X. Para convertir cualquier vídeo en GIF, elige el modo GIF en \"Añadir enlace\".", "Seulement pour les GIF animés de X. Pour transformer n'importe quelle vidéo en GIF, choisissez le mode GIF dans « Ajouter un lien ».", "Nur für animierte GIFs von X. Um ein beliebiges Video in ein GIF zu verwandeln, wähle den GIF-Modus unter „Link hinzufügen“.", "Solo per le GIF animate di X. Per trasformare qualsiasi video in GIF, scegli la modalità GIF in \"Aggiungi link\"."],
    "Playlist": ["Playlist", "Playlist", "Playlist", "Playlist", "Playlist"],
    "só o vídeo do link": ["only the linked video", "solo el vídeo del enlace", "seulement la vidéo du lien", "nur das verlinkte Video", "solo il video del link"],
    "baixar a playlist inteira": ["download the whole playlist", "descargar la playlist entera", "télécharger toute la playlist", "ganze Playlist laden", "scarica tutta la playlist"],
    "só o vídeo": ["video only", "solo el vídeo", "la vidéo seule", "nur das Video", "solo il video"],
    "playlist inteira": ["whole playlist", "playlist entera", "toute la playlist", "ganze Playlist", "tutta la playlist"],
    "Vale também para perfis e canais (YouTube, TikTok, Instagram…).": ["Also applies to profiles and channels (YouTube, TikTok, Instagram…).", "También vale para perfiles y canales (YouTube, TikTok, Instagram…).", "Vaut aussi pour les profils et chaînes (YouTube, TikTok, Instagram…).", "Gilt auch für Profile und Kanäle (YouTube, TikTok, Instagram…).", "Vale anche per profili e canali (YouTube, TikTok, Instagram…)."],
    "Máximo de itens da playlist ou perfil": ["Max items from a playlist or profile", "Máximo de elementos de la playlist o perfil", "Nombre max. d'éléments de la playlist ou du profil", "Höchstzahl an Einträgen aus Playlist oder Profil", "Massimo di elementi della playlist o del profilo"],
    "Limite de velocidade (por download)": ["Speed limit (per download)", "Límite de velocidad (por descarga)", "Limite de vitesse (par téléchargement)", "Geschwindigkeitslimit (pro Download)", "Limite di velocità (per download)"],
    "sem limite": ["no limit", "sin límite", "sans limite", "kein Limit", "nessun limite"],
    "Para o download não deixar a internet da casa lenta.": ["So downloads don't slow down your home internet.", "Para que la descarga no ralentice el internet de casa.", "Pour que le téléchargement ne ralentisse pas internet à la maison.", "Damit Downloads das Internet zu Hause nicht ausbremsen.", "Per non rallentare internet di casa."],
    "Para não gastar a internet toda (ou o plano de dados) de uma vez.": ["So you don't use up all your internet (or data plan) at once.", "Para no gastar todo el internet (o los datos móviles) de una vez.", "Pour ne pas épuiser toute la connexion (ou le forfait) d'un coup.", "Damit nicht das ganze Internet (oder Datenvolumen) auf einmal draufgeht.", "Per non consumare tutta la connessione (o i dati) in una volta."],
    "Aviso do Windows ao terminar": ["Windows notification when done", "Aviso de Windows al terminar", "Notification Windows à la fin", "Windows-Benachrichtigung am Ende", "Notifica di Windows al termine"],
    "Ao fechar a janela": ["When closing the window", "Al cerrar la ventana", "À la fermeture de la fenêtre", "Beim Schließen des Fensters", "Alla chiusura della finestra"],
    "continuar perto do relógio": ["keep running near the clock", "seguir junto al reloj", "rester près de l'horloge", "neben der Uhr weiterlaufen", "resta vicino all'orologio"],
    "sair do programa": ["quit the app", "salir del programa", "quitter le programme", "Programm beenden", "esci dal programma"],
    "Perto do relógio, os downloads continuam. Clique no ícone do Woni para abrir de novo.": ["Near the clock, downloads keep going. Click the Woni icon to open it again.", "Junto al reloj, las descargas continúan. Haz clic en el icono de Woni para abrirlo de nuevo.", "Près de l'horloge, les téléchargements continuent. Cliquez sur l'icône de Woni pour le rouvrir.", "Neben der Uhr laufen die Downloads weiter. Klicke auf das Woni-Symbol, um es wieder zu öffnen.", "Vicino all'orologio i download continuano. Fai clic sull'icona di Woni per riaprirlo."],
    "Downloads ao mesmo tempo": ["Simultaneous downloads", "Descargas simultáneas", "Téléchargements simultanés", "Gleichzeitige Downloads", "Download simultanei"],
    "Os outros esperam na fila.": ["The others wait in the queue.", "Los demás esperan en la cola.", "Les autres attendent dans la file.", "Die anderen warten in der Schlange.", "Gli altri aspettano in coda."],
    "Detectar link copiado": ["Detect copied link", "Detectar enlace copiado", "Détecter un lien copié", "Kopierten Link erkennen", "Rileva link copiato"],
    "Ao voltar para o programa com um link copiado, oferece baixar.": ["When you return to the app with a copied link, it offers to download it.", "Al volver al programa con un enlace copiado, ofrece descargarlo.", "En revenant au programme avec un lien copié, il propose de le télécharger.", "Wenn du mit einem kopierten Link zurückkommst, wird der Download angeboten.", "Quando torni al programma con un link copiato, propone di scaricarlo."],
    "Ao abrir o app com um link copiado, oferece usar.": ["When you open the app with a copied link, it offers to use it.", "Al abrir la app con un enlace copiado, ofrece usarlo.", "À l'ouverture avec un lien copié, il propose de l'utiliser.", "Beim Öffnen mit einem kopierten Link wird angeboten, ihn zu verwenden.", "Aprendo l'app con un link copiato, propone di usarlo."],
    "Cookies do navegador": ["Browser cookies", "Cookies del navegador", "Cookies du navigateur", "Browser-Cookies", "Cookie del browser"],
    "não usar": ["don't use", "no usar", "ne pas utiliser", "nicht verwenden", "non usare"],
    "Para posts privados ou com login. Feche o navegador escolhido antes de baixar. Chrome e Edge protegem os cookies; se falhar, use o Firefox.": ["For private posts or ones that need login. Close the chosen browser before downloading. Chrome and Edge protect their cookies; if it fails, use Firefox.", "Para publicaciones privadas o con inicio de sesión. Cierra el navegador elegido antes de descargar. Chrome y Edge protegen las cookies; si falla, usa Firefox.", "Pour les publications privées ou avec connexion. Fermez le navigateur choisi avant de télécharger. Chrome et Edge protègent leurs cookies ; en cas d'échec, utilisez Firefox.", "Für private Beiträge oder solche mit Login. Schließe den gewählten Browser vor dem Download. Chrome und Edge schützen ihre Cookies; wenn es scheitert, nimm Firefox.", "Per post privati o che richiedono l'accesso. Chiudi il browser scelto prima di scaricare. Chrome ed Edge proteggono i cookie; se non va, usa Firefox."],
    "Procurar atualização": ["Check for updates", "Buscar actualización", "Rechercher une mise à jour", "Nach Updates suchen", "Cerca aggiornamenti"],
    "Atualizar yt-dlp": ["Update yt-dlp", "Actualizar yt-dlp", "Mettre à jour yt-dlp", "yt-dlp aktualisieren", "Aggiorna yt-dlp"],
    "Atualizando…": ["Updating…", "Actualizando…", "Mise à jour…", "Wird aktualisiert…", "Aggiornamento…"],
    "Restaurar padrões": ["Restore defaults", "Restaurar valores predeterminados", "Rétablir les valeurs par défaut", "Standard wiederherstellen", "Ripristina predefiniti"],
    "Ajustes restaurados": ["Settings restored", "Ajustes restaurados", "Réglages rétablis", "Einstellungen zurückgesetzt", "Impostazioni ripristinate"],
    "Os sites mudam com frequência. Se um link parar de funcionar, clique em \"Atualizar yt-dlp\" e reabra o programa.": ["Sites change often. If a link stops working, click \"Update yt-dlp\" and reopen the app.", "Los sitios cambian a menudo. Si un enlace deja de funcionar, haz clic en \"Actualizar yt-dlp\" y vuelve a abrir el programa.", "Les sites changent souvent. Si un lien ne marche plus, cliquez sur « Mettre à jour yt-dlp » et rouvrez le programme.", "Seiten ändern sich oft. Wenn ein Link nicht mehr geht, klicke auf „yt-dlp aktualisieren“ und öffne das Programm neu.", "I siti cambiano spesso. Se un link smette di funzionare, fai clic su \"Aggiorna yt-dlp\" e riapri il programma."],
    "ffmpeg.exe / ffprobe.exe não encontrados ao lado do programa: juntar, converter e o modo mudo não vão funcionar.": ["ffmpeg.exe / ffprobe.exe not found next to the app: merging, converting and muted mode won't work.", "ffmpeg.exe / ffprobe.exe no encontrados junto al programa: unir, convertir y el modo sin sonido no funcionarán.", "ffmpeg.exe / ffprobe.exe introuvables à côté du programme : fusion, conversion et mode muet ne fonctionneront pas.", "ffmpeg.exe / ffprobe.exe nicht neben dem Programm gefunden: Zusammenfügen, Umwandeln und Stumm-Modus gehen nicht.", "ffmpeg.exe / ffprobe.exe non trovati accanto al programma: unione, conversione e modalità muto non funzioneranno."],
    "Não deu para procurar atualização agora.": ["Couldn't check for updates right now.", "No se pudo buscar actualización ahora.", "Impossible de rechercher une mise à jour pour le moment.", "Updates konnten gerade nicht gesucht werden.", "Impossibile cercare aggiornamenti ora."],
    "Você já está na versão mais nova ({0}).": ["You already have the newest version ({0}).", "Ya tienes la versión más reciente ({0}).", "Vous avez déjà la dernière version ({0}).", "Du hast schon die neueste Version ({0}).", "Hai già la versione più recente ({0})."],
    "Versão nova do Woni: {0} (você usa a {1}).": ["New Woni version: {0} (you have {1}).", "Nueva versión de Woni: {0} (usas la {1}).", "Nouvelle version de Woni : {0} (vous avez la {1}).", "Neue Woni-Version: {0} (du hast {1}).", "Nuova versione di Woni: {0} (usi la {1})."],
    "Há uma versão nova do yt-dlp ({0}); você usa a {1}. Atualizar evita erros nos sites.": ["There's a new yt-dlp version ({0}); you have {1}. Updating avoids errors on sites.", "Hay una nueva versión de yt-dlp ({0}); usas la {1}. Actualizar evita errores en los sitios.", "Une nouvelle version de yt-dlp est disponible ({0}) ; vous avez la {1}. Mettre à jour évite des erreurs.", "Es gibt eine neue yt-dlp-Version ({0}); du hast {1}. Aktualisieren vermeidet Fehler.", "C'è una nuova versione di yt-dlp ({0}); usi la {1}. Aggiornare evita errori sui siti."],
    "Não deu para ver as versões: o repositório do Woni no GitHub está privado.": ["Couldn't check versions: Woni's GitHub repository is private.", "No se pudieron ver las versiones: el repositorio de Woni en GitHub es privado.", "Impossible de voir les versions : le dépôt GitHub de Woni est privé.", "Versionen nicht abrufbar: das GitHub-Repository von Woni ist privat.", "Impossibile vedere le versioni: il repository di Woni su GitHub è privato."],
    "Há downloads em andamento: eles vão parar e dá para continuar depois com \"Tentar de novo\". Clique de novo para atualizar.": ["Downloads are in progress: they'll stop and you can resume later with \"Retry\". Click again to update.", "Hay descargas en curso: se detendrán y podrás continuarlas con \"Reintentar\". Haz clic otra vez para actualizar.", "Des téléchargements sont en cours : ils vont s'arrêter, vous pourrez les reprendre avec « Réessayer ». Cliquez à nouveau pour mettre à jour.", "Es laufen Downloads: sie werden gestoppt und lassen sich mit „Erneut versuchen“ fortsetzen. Klicke erneut zum Aktualisieren.", "Ci sono download in corso: si fermeranno e potrai riprenderli con \"Riprova\". Fai di nuovo clic per aggiornare."],

    // ---------- Ajustes: Telegram
    "Conta do Telegram": ["Telegram account", "Cuenta de Telegram", "Compte Telegram", "Telegram-Konto", "Account Telegram"],
    "Sair": ["Sign out", "Cerrar sesión", "Se déconnecter", "Abmelden", "Esci"],
    "Saindo…": ["Signing out…", "Cerrando sesión…", "Déconnexion…", "Abmelden…", "Uscita…"],
    "Conectado como {0}": ["Signed in as {0}", "Conectado como {0}", "Connecté en tant que {0}", "Angemeldet als {0}", "Connesso come {0}"],
    "Links de canais e grupos privados (t.me/c/...) e de canais públicos baixam pela sua conta, em qualidade original.": ["Links from private channels and groups (t.me/c/...) and public channels download through your account, in original quality.", "Los enlaces de canales y grupos privados (t.me/c/...) y de canales públicos se descargan con tu cuenta, en calidad original.", "Les liens de chaînes et groupes privés (t.me/c/...) et de chaînes publiques se téléchargent via votre compte, en qualité d'origine.", "Links aus privaten Kanälen und Gruppen (t.me/c/...) und öffentlichen Kanälen laden über dein Konto, in Originalqualität.", "I link di canali e gruppi privati (t.me/c/...) e di canali pubblici si scaricano con il tuo account, in qualità originale."],
    "Sem login, o Woni só baixa de canais públicos. Para canais e grupos privados (links t.me/c/...), entre com a sua conta. A sessão fica salva só neste PC.": ["Without signing in, Woni only downloads from public channels. For private channels and groups (t.me/c/... links), sign in with your account. The session is saved only on this PC.", "Sin iniciar sesión, Woni solo descarga de canales públicos. Para canales y grupos privados (enlaces t.me/c/...), entra con tu cuenta. La sesión se guarda solo en este PC.", "Sans connexion, Woni ne télécharge que depuis les chaînes publiques. Pour les chaînes et groupes privés (liens t.me/c/...), connectez-vous. La session reste uniquement sur ce PC.", "Ohne Anmeldung lädt Woni nur aus öffentlichen Kanälen. Für private Kanäle und Gruppen (t.me/c/...-Links) melde dich an. Die Sitzung bleibt nur auf diesem PC.", "Senza accesso, Woni scarica solo dai canali pubblici. Per canali e gruppi privati (link t.me/c/...), accedi con il tuo account. La sessione resta solo su questo PC."],
    "api_id e api_hash": ["api_id and api_hash", "api_id y api_hash", "api_id et api_hash", "api_id und api_hash", "api_id e api_hash"],
    "Crie em my.telegram.org > API development tools (é grátis).": ["Create them at my.telegram.org > API development tools (it's free).", "Créalos en my.telegram.org > API development tools (es gratis).", "Créez-les sur my.telegram.org > API development tools (c'est gratuit).", "Erstelle sie unter my.telegram.org > API development tools (kostenlos).", "Creali su my.telegram.org > API development tools (è gratis)."],
    "Telefone": ["Phone", "Teléfono", "Téléphone", "Telefon", "Telefono"],
    "Enviar código": ["Send code", "Enviar código", "Envoyer le code", "Code senden", "Invia codice"],
    "Enviando…": ["Sending…", "Enviando…", "Envoi…", "Wird gesendet…", "Invio…"],
    "Código que chegou no Telegram": ["Code you received on Telegram", "Código que llegó a Telegram", "Code reçu sur Telegram", "Code aus Telegram", "Codice arrivato su Telegram"],
    "senha das duas etapas": ["two-step password", "contraseña de dos pasos", "mot de passe en deux étapes", "Passwort der Zwei-Schritt-Bestätigung", "password in due passaggi"],
    "Entrar": ["Sign in", "Entrar", "Se connecter", "Anmelden", "Accedi"],
    "Entrando…": ["Signing in…", "Entrando…", "Connexion…", "Anmelden…", "Accesso…"],
    "Sua conta tem verificação em duas etapas: digite também a senha.": ["Your account has two-step verification: type the password too.", "Tu cuenta tiene verificación en dos pasos: escribe también la contraseña.", "Votre compte a la validation en deux étapes : saisissez aussi le mot de passe.", "Dein Konto hat Zwei-Schritt-Bestätigung: gib auch das Passwort ein.", "Il tuo account ha la verifica in due passaggi: inserisci anche la password."],
    "Código enviado para o seu Telegram.": ["Code sent to your Telegram.", "Código enviado a tu Telegram.", "Code envoyé sur votre Telegram.", "Code an dein Telegram gesendet.", "Codice inviato al tuo Telegram."],
    "Conta do Telegram conectada.": ["Telegram account connected.", "Cuenta de Telegram conectada.", "Compte Telegram connecté.", "Telegram-Konto verbunden.", "Account Telegram collegato."],
    "Ao colar o link de um canal inteiro (t.me/nome_do_canal)": ["When pasting a whole channel link (t.me/channel_name)", "Al pegar el enlace de un canal entero (t.me/nombre_del_canal)", "En collant le lien d'une chaîne entière (t.me/nom_de_la_chaine)", "Beim Einfügen eines ganzen Kanals (t.me/kanalname)", "Incollando il link di un intero canale (t.me/nome_canale)"],
    "últimos 10 posts": ["last 10 posts", "últimas 10 publicaciones", "10 dernières publications", "letzte 10 Beiträge", "ultimi 10 post"],
    "Baixa as fotos e os vídeos dos posts mais recentes.": ["Downloads the photos and videos from the latest posts.", "Descarga las fotos y los vídeos de las publicaciones más recientes.", "Télécharge les photos et vidéos des publications les plus récentes.", "Lädt Fotos und Videos der neuesten Beiträge.", "Scarica le foto e i video dei post più recenti."],

    // ---------- celular
    "Abrir a pasta Download": ["Open the Download folder", "Abrir la carpeta Download", "Ouvrir le dossier Download", "Download-Ordner öffnen", "Apri la cartella Download"],
    "Auto": ["Auto", "Auto", "Auto", "Auto", "Auto"],
    "Legenda e trecho": ["Subtitles and clip", "Subtítulos y fragmento", "Sous-titres et extrait", "Untertitel und Ausschnitt", "Sottotitoli e spezzone"],
    "sem": ["none", "sin", "aucun", "keine", "nessuno"],
    "embutida": ["embedded", "incrustado", "intégré", "eingebettet", "incorporato"],
    "Usar": ["Use", "Usar", "Utiliser", "Verwenden", "Usa"],
    "Link recebido. Escolha o modo e toque em Baixar.": ["Link received. Choose the mode and tap Download.", "Enlace recibido. Elige el modo y toca Descargar.", "Lien reçu. Choisissez le mode et touchez Télécharger.", "Link empfangen. Wähle den Modus und tippe auf Herunterladen.", "Link ricevuto. Scegli la modalità e tocca Scarica."],
    "Nenhum download ainda. Cole um link acima ou use Compartilhar → Woni em outro app.": ["No downloads yet. Paste a link above or use Share → Woni in another app.", "Aún no hay descargas. Pega un enlace arriba o usa Compartir → Woni en otra app.", "Aucun téléchargement pour l'instant. Collez un lien ci-dessus ou utilisez Partager → Woni dans une autre app.", "Noch keine Downloads. Füge oben einen Link ein oder nutze Teilen → Woni in einer anderen App.", "Ancora nessun download. Incolla un link qui sopra o usa Condividi → Woni in un'altra app."],
    "Nada aqui.": ["Nothing here.", "Nada aquí.", "Rien ici.", "Hier ist nichts.", "Niente qui."],
    "Abrir": ["Open", "Abrir", "Ouvrir", "Öffnen", "Apri"],
    "Compartilhar": ["Share", "Compartir", "Partager", "Teilen", "Condividi"],
    "Abrir o link no navegador": ["Open the link in the browser", "Abrir el enlace en el navegador", "Ouvrir le lien dans le navigateur", "Link im Browser öffnen", "Apri il link nel browser"],
    "Copiar link": ["Copy link", "Copiar enlace", "Copier le lien", "Link kopieren", "Copia link"],
    "Link copiado": ["Link copied", "Enlace copiado", "Lien copié", "Link kopiert", "Link copiato"],
    "Remover da lista": ["Remove from list", "Quitar de la lista", "Retirer de la liste", "Aus der Liste entfernen", "Rimuovi dall'elenco"],
    "Limpar concluídos e erros da lista": ["Clear completed and failed from the list", "Quitar completados y errores de la lista", "Effacer les terminés et les erreurs de la liste", "Fertige und fehlgeschlagene aus der Liste löschen", "Togli completati ed errori dall'elenco"],
    "Lista limpa": ["List cleared", "Lista limpia", "Liste effacée", "Liste geleert", "Elenco svuotato"],
    "Voltar": ["Back", "Volver", "Retour", "Zurück", "Indietro"],
    "Onde os arquivos ficam": ["Where files are saved", "Dónde quedan los archivos", "Où sont les fichiers", "Wo die Dateien landen", "Dove finiscono i file"],
    "Aparecem no app de arquivos e na galeria.": ["They show up in the Files app and the gallery.", "Aparecen en la app de archivos y en la galería.", "Ils apparaissent dans l'app Fichiers et la galerie.", "Sie erscheinen in der Dateien-App und in der Galerie.", "Compaiono nell'app File e nella galleria."],
    "Avisar quando terminar": ["Notify when done", "Avisar al terminar", "Prévenir à la fin", "Benachrichtigen, wenn fertig", "Avvisa al termine"],
    "Mostra uma notificação quando os downloads acabam.": ["Shows a notification when downloads finish.", "Muestra una notificación cuando terminan las descargas.", "Affiche une notification à la fin des téléchargements.", "Zeigt eine Benachrichtigung, wenn Downloads fertig sind.", "Mostra una notifica quando i download finiscono."],
    "Canal do Telegram (t.me/nome_do_canal)": ["Telegram channel (t.me/channel_name)", "Canal de Telegram (t.me/nombre_del_canal)", "Chaîne Telegram (t.me/nom_de_la_chaine)", "Telegram-Kanal (t.me/kanalname)", "Canale Telegram (t.me/nome_canale)"],
    "Quantos posts recentes baixar (fotos e vídeos). Só canais públicos.": ["How many recent posts to download (photos and videos). Public channels only.", "Cuántas publicaciones recientes descargar (fotos y vídeos). Solo canales públicos.", "Combien de publications récentes télécharger (photos et vidéos). Chaînes publiques seulement.", "Wie viele neue Beiträge geladen werden (Fotos und Videos). Nur öffentliche Kanäle.", "Quanti post recenti scaricare (foto e video). Solo canali pubblici."],
    "Preparando o yt-dlp. Na primeira vez leva alguns segundos.": ["Getting yt-dlp ready. The first time takes a few seconds.", "Preparando yt-dlp. La primera vez tarda unos segundos.", "Préparation de yt-dlp. La première fois prend quelques secondes.", "yt-dlp wird vorbereitet. Beim ersten Mal dauert es ein paar Sekunden.", "Preparazione di yt-dlp. La prima volta servono alcuni secondi."],
    "O app já confere uma atualização do yt-dlp por dia. Se um link parar de funcionar, toque em \"Atualizar yt-dlp\".": ["The app already checks for a yt-dlp update once a day. If a link stops working, tap \"Update yt-dlp\".", "La app ya busca una actualización de yt-dlp al día. Si un enlace deja de funcionar, toca \"Actualizar yt-dlp\".", "L'app vérifie déjà une mise à jour de yt-dlp par jour. Si un lien ne marche plus, touchez « Mettre à jour yt-dlp ».", "Die App sucht schon einmal am Tag nach yt-dlp-Updates. Wenn ein Link nicht mehr geht, tippe auf „yt-dlp aktualisieren“.", "L'app controlla già un aggiornamento di yt-dlp al giorno. Se un link smette di funzionare, tocca \"Aggiorna yt-dlp\"."],
    "Só o som: {0}.": ["Sound only: {0}.", "Solo el sonido: {0}.", "Son seulement : {0}.", "Nur Ton: {0}.", "Solo il suono: {0}."],
    "Vídeo com som: {0}.": ["Video with sound: {0}.", "Vídeo con sonido: {0}.", "Vidéo avec son : {0}.", "Video mit Ton: {0}.", "Video con audio: {0}."],
    "Vídeo sem som: {0}.": ["Video without sound: {0}.", "Vídeo sin sonido: {0}.", "Vidéo sans son : {0}.", "Video ohne Ton: {0}.", "Video senza audio: {0}."]
  };

  // ---------- motor
  var mapa = {}, padroes = [];
  function preparar(idioma) {
    mapa = {}; padroes = [];
    var i = IDIOMAS.indexOf(idioma);
    if (i < 0) return;
    for (var k in T) {
      var v = T[k][i];
      if (/\{#?0\}/.test(k)) {
        // {#0} só aceita número; {0} aceita qualquer texto
        var re = "^" + k.replace(/[.*+?^$()|[\]\\]/g, "\\$&").replace(/\{#(\d)\}/g, "([\\d.,]+)").replace(/\{(\d)\}/g, "(.+?)") + "$";
        padroes.push([new RegExp(re), v]);
      } else mapa[k] = v;
    }
  }
  function traduzirTexto(s) {
    if (!s) return s;
    var m = s.match(/^(\s*)([\s\S]*?)(\s*)$/), ini = m[1], meio = m[2], fim = m[3];
    if (!meio) return s;
    var r = traduzirMeio(meio);
    return r == null ? s : ini + r + fim;
  }
  function traduzirMeio(meio) {
    if (Object.prototype.hasOwnProperty.call(mapa, meio)) return mapa[meio];
    for (var i = 0; i < padroes.length; i++) {
      var m = meio.match(padroes[i][0]);
      if (m) return padroes[i][1].replace(/\{(\d)\}/g, function (_, n) { var p = m[+n + 1]; var t = traduzirMeio(p); return t == null ? p : t; });
    }
    if (meio.indexOf(" · ") > 0) {
      var partes = meio.split(" · "), mudou = false;
      for (var j = 0; j < partes.length; j++) { var t = traduzirMeio(partes[j]); if (t != null) { partes[j] = t; mudou = true; } }
      return mudou ? partes.join(" · ") : null;
    }
    return null;
  }

  // Guarda o texto original (em português) de cada nó para poder trocar de idioma e voltar.
  var originais = new WeakMap(), postos = new WeakMap();
  var ATRIBUTOS = ["title", "placeholder", "aria-label"];
  function noTexto(n) {
    var p = n.parentElement;
    // .t são títulos de vídeos e links: conteúdo da pessoa, nunca traduzido
    if (!p || p.closest("script,style,input,textarea,[data-sem-traducao],.t,#faixa-link-url,#tg-nome")) return;
    var atual = n.nodeValue;
    if (postos.get(n) !== atual) originais.set(n, atual);  // o programa escreveu um texto novo
    var orig = originais.get(n);
    var novo = mapa.__ativo ? traduzirTexto(orig) : orig;
    if (novo !== atual) n.nodeValue = novo;
    postos.set(n, novo);
  }
  function noElemento(e) {
    if (e.closest && e.closest("[data-sem-traducao]")) return;
    for (var i = 0; i < ATRIBUTOS.length; i++) {
      var a = ATRIBUTOS[i], v = e.getAttribute && e.getAttribute(a);
      if (v == null) continue;
      var chave = "data-pt-" + a, posto = e.getAttribute("data-posto-" + a);
      if (posto !== v) e.setAttribute(chave, v);
      var orig = e.getAttribute(chave);
      var novo = mapa.__ativo ? traduzirTexto(orig) : orig;
      if (novo !== v) e.setAttribute(a, novo);
      e.setAttribute("data-posto-" + a, novo);
    }
  }
  function varrer(raiz) {
    if (raiz.nodeType === 3) return noTexto(raiz);
    if (raiz.nodeType !== 1) return;
    noElemento(raiz);
    var w = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    while (w.nextNode()) { var n = w.currentNode; if (n.nodeType === 3) noTexto(n); else noElemento(n); }
  }
  var observador = new MutationObserver(function (lista) {
    observador.disconnect();
    for (var i = 0; i < lista.length; i++) {
      var m = lista[i];
      if (m.type === "characterData") noTexto(m.target);
      else if (m.type === "attributes") noElemento(m.target);
      else for (var j = 0; j < m.addedNodes.length; j++) varrer(m.addedNodes[j]);
    }
    ligar();
  });
  function ligar() {
    observador.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATRIBUTOS });
  }

  function resolver(escolha) {
    if (escolha && escolha !== "auto") return escolha;
    var ls = navigator.languages || [navigator.language || "pt"];
    for (var i = 0; i < ls.length; i++) {
      var c = String(ls[i]).slice(0, 2).toLowerCase();
      if (c === "pt" || IDIOMAS.indexOf(c) >= 0) return c;
    }
    return "en";
  }
  var idiomaAtual = "pt";
  function aplicar(escolha) {
    idiomaAtual = resolver(escolha);
    preparar(idiomaAtual);
    mapa.__ativo = idiomaAtual !== "pt";
    document.documentElement.lang = idiomaAtual === "pt" ? "pt-BR" : idiomaAtual;
    observador.disconnect();
    varrer(document.body);
    ligar();
  }

  window.WoniIdioma = {
    aplicar: aplicar,
    atual: function () { return idiomaAtual; },
    nomes: NOMES,
    t: function (s) { return mapa.__ativo ? traduzirTexto(s) : s; }
  };
})();
