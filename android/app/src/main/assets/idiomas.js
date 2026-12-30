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
    "vídeos e músicas": ["videos and music", "videos y música", "vidéos et musique", "Videos und Musik", "video e musica"],
    "Biblioteca": ["Library", "Biblioteca", "Bibliothèque", "Bibliothek", "Libreria"],
    "Status": ["Status", "Estado", "Statut", "Status", "Stato"],
    "Todos": ["All", "Todos", "Tous", "Alle", "Tutti"],
    "Vídeo": ["Video", "Vídeo", "Vidéo", "Video", "Video"],
    "Áudio": ["Audio", "Audio", "Audio", "Audio", "Audio"],
    "Mudo": ["Muted", "Sin sonido", "Muet", "Stumm", "Muto"],
    "GIF": ["GIF", "GIF", "GIF", "GIF", "GIF"],
    "Em andamento": ["In progress", "En curso", "En cours", "Läuft", "In corso"],
    "Concluídos": ["Completed", "Completados", "Terminés", "Fertig", "Completati"],
    "Com erro": ["Failed", "Con error", "En erreur", "Fehlgeschlagen", "Con errore"],
    "Tema": ["Theme", "Tema", "Thème", "Design", "Tema"],
    "Trocar as cores do programa": ["Change the app colors", "Cambiar los colores del programa", "Changer les couleurs du programme", "Farben des Programms ändern", "Cambia i colori del programma"],
    "Adicionar link": ["Add link", "Añadir enlace", "Ajouter un lien", "Link hinzufügen", "Aggiungi link"],
    "Adicionar link (Ctrl+N)": ["Add link (Ctrl+N)", "Añadir enlace (Ctrl+N)", "Ajouter un lien (Ctrl+N)", "Link hinzufügen (Strg+N)", "Aggiungi link (Ctrl+N)"],
    "Parar": ["Stop", "Detener", "Arrêter", "Stoppen", "Ferma"],
    "Parar os selecionados": ["Stop the selected ones", "Detener los seleccionados", "Arrêter la sélection", "Ausgewählte stoppen", "Ferma i selezionati"],
    "Ações": ["Actions", "Acciones", "Actions", "Aktionen", "Azioni"],
    "Galeria: baixados e abertos no Woni": ["Gallery: downloaded and opened in Woni", "Galería: descargados y abiertos en Woni", "Galerie : téléchargés et ouverts dans Woni", "Galerie: in Woni geladen und geöffnet", "Galleria: scaricati e aperti in Woni"],
    "Galeria": ["Gallery", "Galería", "Galerie", "Galerie", "Galleria"],
    "Buscar": ["Search", "Buscar", "Rechercher", "Suchen", "Cerca"],
    "Grade": ["Grid", "Cuadrícula", "Grille", "Raster", "Griglia"],
    "Lista": ["List", "Lista", "Liste", "Liste", "Elenco"],
    "Tamanho das miniaturas": ["Thumbnail size", "Tamaño de las miniaturas", "Taille des miniatures", "Größe der Vorschaubilder", "Dimensione delle miniature"],
    "Ajustes (tema, idioma, qualidade)": ["Settings (theme, language, quality)", "Ajustes (tema, idioma, calidad)", "Réglages (thème, langue, qualité)", "Einstellungen (Design, Sprache, Qualität)", "Impostazioni (tema, lingua, qualità)"],
    "Espere o corte terminar ou pare antes de voltar": ["Wait for the cut to finish or stop it before going back", "Espera a que termine el corte o detenlo antes de volver", "Attendez la fin de la découpe ou arrêtez-la avant de revenir", "Warte, bis der Schnitt fertig ist, oder stoppe ihn, bevor du zurückgehst", "Attendi la fine del taglio o fermalo prima di tornare"],
    "Voltar para a galeria do Cortar": ["Back to the Cut gallery", "Volver a la galería de Recortar", "Retour à la galerie Découper", "Zurück zur Schneiden-Galerie", "Torna alla galleria di Taglia"],
    "Procurar atualização do app": ["Check for app update", "Buscar actualización de la app", "Rechercher une mise à jour", "Nach App-Update suchen", "Cerca aggiornamento dell'app"],
    "Procurando…": ["Checking…", "Buscando…", "Recherche…", "Suche…", "Ricerca…"],
    "Não deu para procurar atualização. Confira a internet.": ["Couldn't check for updates. Check your internet.", "No se pudo buscar actualizaciones. Revisa la conexión.", "Impossible de rechercher une mise à jour. Vérifiez la connexion.", "Suche nach Updates fehlgeschlagen. Prüfe die Internetverbindung.", "Impossibile cercare aggiornamenti. Controlla la connessione."],
    "Você já tem a versão mais nova ({0})": ["You already have the latest version ({0})", "Ya tienes la versión más nueva ({0})", "Vous avez déjà la dernière version ({0})", "Du hast schon die neueste Version ({0})", "Hai già la versione più recente ({0})"],
    "Nova versão do Woni: {0}": ["New Woni version: {0}", "Nueva versión de Woni: {0}", "Nouvelle version de Woni : {0}", "Neue Woni-Version: {0}", "Nuova versione di Woni: {0}"],
    "Toque em Baixar, abra o arquivo baixado e confirme a instalação. Se o Android disser que o app não é compatível, desinstale a versão atual e instale de novo (a lista do app é apagada, mas os arquivos continuam em Download/Woni).": ["Tap Download, open the downloaded file and confirm the install. If Android says the app isn't compatible, uninstall the current version and install again (the app's list is erased, but the files stay in Download/Woni).", "Toca Descargar, abre el archivo descargado y confirma la instalación. Si Android dice que la app no es compatible, desinstala la versión actual e instala de nuevo (la lista de la app se borra, pero los archivos siguen en Download/Woni).", "Touchez Télécharger, ouvrez le fichier téléchargé et confirmez l'installation. Si Android indique que l'app n'est pas compatible, désinstallez la version actuelle puis réinstallez (la liste de l'app est effacée, mais les fichiers restent dans Download/Woni).", "Tippe auf Herunterladen, öffne die Datei und bestätige die Installation. Wenn Android meldet, dass die App nicht kompatibel ist, deinstalliere die aktuelle Version und installiere neu (die Liste der App wird gelöscht, die Dateien bleiben in Download/Woni).", "Tocca Scarica, apri il file scaricato e conferma l'installazione. Se Android dice che l'app non è compatibile, disinstalla la versione attuale e reinstalla (l'elenco dell'app viene cancellato, ma i file restano in Download/Woni)."],
    "Agora não": ["Not now", "Ahora no", "Pas maintenant", "Nicht jetzt", "Non ora"],
    "Atualizar": ["Update", "Actualizar", "Mettre à jour", "Aktualisieren", "Aggiorna"],
    "Baixando… {#0}%": ["Downloading… {0}%", "Descargando… {0}%", "Téléchargement… {0} %", "Lädt… {0} %", "Download… {0}%"],
    "Permita instalar apps do Woni e toque em Atualizar de novo": ["Allow Woni to install apps and tap Update again", "Permite que Woni instale apps y toca Actualizar de nuevo", "Autorisez Woni à installer des apps et touchez de nouveau Mettre à jour", "Erlaube Woni, Apps zu installieren, und tippe erneut auf Aktualisieren", "Consenti a Woni di installare app e tocca di nuovo Aggiorna"],
    "Não deu para baixar a atualização. Confira a internet.": ["Couldn't download the update. Check your internet.", "No se pudo descargar la actualización. Revisa la conexión.", "Impossible de télécharger la mise à jour. Vérifiez la connexion.", "Update konnte nicht geladen werden. Prüfe die Internetverbindung.", "Impossibile scaricare l'aggiornamento. Controlla la connessione."],
    "Toque em Atualizar: o Woni baixa a versão nova e abre o instalador. Se o Android disser que o app não é compatível, desinstale a versão atual e instale de novo (a lista do app é apagada, mas os arquivos continuam em Download/Woni).": ["Tap Update: Woni downloads the new version and opens the installer. If Android says the app isn't compatible, uninstall the current version and install again (the app's list is erased, but the files stay in Download/Woni).", "Toca Actualizar: Woni descarga la versión nueva y abre el instalador. Si Android dice que la app no es compatible, desinstala la versión actual e instala de nuevo (la lista de la app se borra, pero los archivos siguen en Download/Woni).", "Touchez Mettre à jour : Woni télécharge la nouvelle version et ouvre l'installateur. Si Android indique que l'app n'est pas compatible, désinstallez la version actuelle puis réinstallez (la liste de l'app est effacée, mais les fichiers restent dans Download/Woni).", "Tippe auf Aktualisieren: Woni lädt die neue Version und öffnet die Installation. Wenn Android meldet, dass die App nicht kompatibel ist, deinstalliere die aktuelle Version und installiere neu (die Liste der App wird gelöscht, die Dateien bleiben in Download/Woni).", "Tocca Aggiorna: Woni scarica la nuova versione e apre l'installazione. Se Android dice che l'app non è compatibile, disinstalla la versione attuale e reinstalla (l'elenco dell'app viene cancellato, ma i file restano in Download/Woni)."],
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
    "auto": ["auto", "auto", "auto", "auto", "auto"],
    "áudio": ["audio", "audio", "audio", "Audio", "audio"],
    "vídeo": ["video", "vídeo", "vidéo", "Video", "video"],
    "mudo": ["muted", "sin sonido", "muet", "stumm", "muto"],
    "gif": ["gif", "gif", "gif", "GIF", "gif"],

    // ---------- janela Adicionar link
    "Link": ["Link", "Enlace", "Lien", "Link", "Link"],
    "cole o link aqui": ["paste the link here", "pega el enlace aquí", "collez le lien ici", "Link hier einfügen", "incolla il link qui"],
    "Colar": ["Paste", "Pegar", "Coller", "Einfügen", "Incolla"],
    "YouTube, Instagram, TikTok, X, Pinterest e muitos outros sites.": ["YouTube, Instagram, TikTok, X, Pinterest and many other sites.", "YouTube, Instagram, TikTok, X, Pinterest y muchos otros sitios.", "YouTube, Instagram, TikTok, X, Pinterest et bien d'autres sites.", "YouTube, Instagram, TikTok, X, Pinterest und viele andere Seiten.", "YouTube, Instagram, TikTok, X, Pinterest e molti altri siti."],
    "Qualidade": ["Quality", "Calidad", "Qualité", "Qualität", "Qualità"],
    "Ver qualidades deste link": ["See this link's qualities", "Ver calidades de este enlace", "Voir les qualités de ce lien", "Qualitäten dieses Links anzeigen", "Vedi le qualità di questo link"],
    "Ver qualidades": ["See qualities", "Ver calidades", "Voir les qualités", "Qualitäten anzeigen", "Vedi qualità"],
    "Lendo o link…": ["Reading the link…", "Leyendo el enlace…", "Lecture du lien…", "Link wird gelesen…", "Lettura del link…"],
    "Usa a qualidade dos Ajustes. Clique em \"Ver qualidades\" para escolher com o tamanho de cada uma.": ["Uses the quality from Settings. Click \"See qualities\" to pick one and see each size.", "Usa la calidad de Ajustes. Haz clic en \"Ver calidades\" para elegir viendo el tamaño de cada una.", "Utilise la qualité des Réglages. Cliquez sur « Voir les qualités » pour choisir en voyant la taille de chacune.", "Verwendet die Qualität aus den Einstellungen. Klicke auf „Qualitäten anzeigen“, um mit Größenangabe zu wählen.", "Usa la qualità delle Impostazioni. Fai clic su \"Vedi qualità\" per scegliere vedendo la dimensione di ciascuna."],
    "padrão dos Ajustes": ["Settings default", "predeterminada de Ajustes", "par défaut des Réglages", "Standard aus Einstellungen", "predefinita delle Impostazioni"],
    "Os tamanhos são aproximados.": ["Sizes are approximate.", "Los tamaños son aproximados.", "Les tailles sont approximatives.", "Die Größen sind ungefähr.", "Le dimensioni sono approssimative."],
    "O site não informou as qualidades: vai a dos Ajustes.": ["The site didn't list its qualities: the one from Settings will be used.", "El sitio no informó las calidades: se usará la de Ajustes.", "Le site n'a pas indiqué les qualités : celle des Réglages sera utilisée.", "Die Seite nennt keine Qualitäten: es wird die aus den Einstellungen verwendet.", "Il sito non indica le qualità: verrà usata quella delle Impostazioni."],
    "É uma playlist com {#0} itens: usa a qualidade dos Ajustes em todos.": ["It's a playlist with {0} items: the quality from Settings is used for all.", "Es una playlist con {0} elementos: se usa la calidad de Ajustes en todos.", "C'est une playlist de {0} éléments : la qualité des Réglages s'applique à tous.", "Es ist eine Playlist mit {0} Einträgen: für alle gilt die Qualität aus den Einstellungen.", "È una playlist con {0} elementi: per tutti si usa la qualità delle Impostazioni."],
    "Cole um link primeiro": ["Paste a link first", "Pega un enlace primero", "Collez d'abord un lien", "Füge zuerst einen Link ein", "Incolla prima un link"],
    "Não deu para ler o link.": ["Couldn't read the link.", "No se pudo leer el enlace.", "Impossible de lire le lien.", "Der Link konnte nicht gelesen werden.", "Impossibile leggere il link."],
    "Modo": ["Mode", "Modo", "Mode", "Modus", "Modalità"],
    "vídeo + áudio": ["video + audio", "vídeo + audio", "vidéo + audio", "Video + Audio", "video + audio"],
    "só o som": ["sound only", "solo el sonido", "son seul", "nur Ton", "solo audio"],
    "vídeo sem som": ["no sound", "solo imagen", "sans le son", "ohne Ton", "senza audio"],
    "Auto (vídeo + áudio)": ["Auto (video + audio)", "Auto (vídeo + audio)", "Auto (vidéo + audio)", "Auto (Video + Audio)", "Auto (video + audio)"],
    "Áudio (só o som)": ["Audio (sound only)", "Audio (solo el sonido)", "Audio (son seulement)", "Audio (nur Ton)", "Audio (solo il suono)"],
    "Mudo (vídeo sem som)": ["Muted (video without sound)", "Sin sonido (vídeo sin audio)", "Muet (vidéo sans son)", "Stumm (Video ohne Ton)", "Muto (video senza audio)"],
    "GIF (animado)": ["GIF (animated)", "GIF (animado)", "GIF (animé)", "GIF (animiert)", "GIF (animata)"],
    "de": ["from", "de", "de", "von", "da"],
    "até": ["to", "hasta", "à", "bis", "a"],
    "fim": ["end", "fin", "fin", "Ende", "fine"],
    "Cancelar": ["Cancel", "Cancelar", "Annuler", "Abbrechen", "Annulla"],
    "Baixar": ["Download", "Descargar", "Télécharger", "Herunterladen", "Scarica"],
    "Download adicionado": ["Download added", "Descarga añadida", "Téléchargement ajouté", "Download hinzugefügt", "Download aggiunto"],
    "Área de transferência vazia": ["Clipboard is empty", "El portapapeles está vacío", "Le presse-papiers est vide", "Die Zwischenablage ist leer", "Gli appunti sono vuoti"],
    "Mude em Ajustes.": ["Change it in Settings.", "Cámbialo en Ajustes.", "Modifiable dans les Réglages.", "Änderbar in den Einstellungen.", "Puoi cambiarlo nelle Impostazioni."],
    "Vídeo: {0}, {1}, formato {2}. Mude em Ajustes.": ["Video: {0}, {1}, {2} format. Change it in Settings.", "Vídeo: {0}, {1}, formato {2}. Cámbialo en Ajustes.", "Vidéo : {0}, {1}, format {2}. Modifiable dans les Réglages.", "Video: {0}, {1}, Format {2}. Änderbar in den Einstellungen.", "Video: {0}, {1}, formato {2}. Puoi cambiarlo nelle Impostazioni."],
    "Vídeo: {0}, {1}, formato {2}.": ["Video: {0}, {1}, {2} format.", "Vídeo: {0}, {1}, formato {2}.", "Vidéo : {0}, {1}, format {2}.", "Video: {0}, {1}, Format {2}.", "Video: {0}, {1}, formato {2}."],
    "Áudio: {0}. Mude em Ajustes.": ["Audio: {0}. Change it in Settings.", "Audio: {0}. Cámbialo en Ajustes.", "Audio : {0}. Modifiable dans les Réglages.", "Audio: {0}. Änderbar in den Einstellungen.", "Audio: {0}. Puoi cambiarlo nelle Impostazioni."],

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
    "todos": ["all", "todos", "tous", "alle", "tutti"],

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

    // ---------- celular
    "Abrir a pasta Download": ["Open the Download folder", "Abrir la carpeta Download", "Ouvrir le dossier Download", "Download-Ordner öffnen", "Apri la cartella Download"],
    "Auto": ["Auto", "Auto", "Auto", "Auto", "Auto"],
    "sem": ["none", "sin", "aucun", "keine", "nessuno"],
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
    "Preparando o yt-dlp. Na primeira vez leva alguns segundos.": ["Getting yt-dlp ready. The first time takes a few seconds.", "Preparando yt-dlp. La primera vez tarda unos segundos.", "Préparation de yt-dlp. La première fois prend quelques secondes.", "yt-dlp wird vorbereitet. Beim ersten Mal dauert es ein paar Sekunden.", "Preparazione di yt-dlp. La prima volta servono alcuni secondi."],
    "O app já confere uma atualização do yt-dlp por dia. Se um link parar de funcionar, toque em \"Atualizar yt-dlp\".": ["The app already checks for a yt-dlp update once a day. If a link stops working, tap \"Update yt-dlp\".", "La app ya busca una actualización de yt-dlp al día. Si un enlace deja de funcionar, toca \"Actualizar yt-dlp\".", "L'app vérifie déjà une mise à jour de yt-dlp par jour. Si un lien ne marche plus, touchez « Mettre à jour yt-dlp ».", "Die App sucht schon einmal am Tag nach yt-dlp-Updates. Wenn ein Link nicht mehr geht, tippe auf „yt-dlp aktualisieren“.", "L'app controlla già un aggiornamento di yt-dlp al giorno. Se un link smette di funzionare, tocca \"Aggiorna yt-dlp\"."],
    "Só o som: {0}.": ["Sound only: {0}.", "Solo el sonido: {0}.", "Son seulement : {0}.", "Nur Ton: {0}.", "Solo il suono: {0}."],
    "Vídeo com som: {0}.": ["Video with sound: {0}.", "Vídeo con sonido: {0}.", "Vidéo avec son : {0}.", "Video mit Ton: {0}.", "Video con audio: {0}."],
    "Vídeo sem som: {0}.": ["Video without sound: {0}.", "Vídeo sin sonido: {0}.", "Vidéo sans son : {0}.", "Video ohne Ton: {0}.", "Video senza audio: {0}."],
    "O Windows não deixou trocar os arquivos do Woni. Feche o Woni e tente de novo, ou instale pelo Woni-Setup.exe.": ["Windows didn't allow replacing Woni's files. Close Woni and try again, or install with Woni-Setup.exe.", "Windows no permitió reemplazar los archivos de Woni. Cierra Woni e inténtalo de nuevo, o instala con Woni-Setup.exe.", "Windows n'a pas permis de remplacer les fichiers de Woni. Fermez Woni et réessayez, ou installez avec Woni-Setup.exe.", "Windows hat das Ersetzen der Woni-Dateien nicht erlaubt. Schließe Woni und versuche es erneut oder installiere mit Woni-Setup.exe.", "Windows non ha permesso di sostituire i file di Woni. Chiudi Woni e riprova, oppure installa con Woni-Setup.exe."],
    // ---------- aba Cortar
    "Ferramentas": ["Tools", "Herramientas", "Outils", "Werkzeuge", "Strumenti"],
    "Cortar vídeo": ["Trim video", "Recortar video", "Couper une vidéo", "Video schneiden", "Taglia video"],
    "Cortar": ["Trim", "Recortar", "Couper", "Schneiden", "Taglia"],
    "Cortar o vídeo selecionado (ou abrir um do PC)": ["Trim the selected video (or open one from this PC)", "Recortar el video seleccionado (o abrir uno del PC)", "Couper la vidéo sélectionnée (ou en ouvrir une du PC)", "Ausgewähltes Video schneiden (oder eins vom PC öffnen)", "Taglia il video selezionato (o aprine uno dal PC)"],
    "Voltar para a lista de downloads": ["Back to the downloads list", "Volver a la lista de descargas", "Retour à la liste des téléchargements", "Zurück zur Downloadliste", "Torna all'elenco dei download"],
    "Downloads": ["Downloads", "Descargas", "Téléchargements", "Downloads", "Download"],
    "Abra um vídeo para começar": ["Open a video to start", "Abre un video para empezar", "Ouvrez une vidéo pour commencer", "Öffne ein Video, um zu beginnen", "Apri un video per iniziare"],
    "Abrir um vídeo ou áudio do PC": ["Open a video or audio file from this PC", "Abrir un video o audio del PC", "Ouvrir une vidéo ou un audio du PC", "Video oder Audio vom PC öffnen", "Apri un video o un audio dal PC"],
    "Abrir vídeo": ["Open video", "Abrir video", "Ouvrir une vidéo", "Video öffnen", "Apri video"],
    "Cortar um vídeo": ["Trim a video", "Recortar un video", "Couper une vidéo", "Ein Video schneiden", "Taglia un video"],
    "Abra um vídeo do PC ou escolha um que você baixou. Depois marque o começo e o fim e salve só esse pedaço.": ["Open a video from this PC or pick one you downloaded. Then mark the start and the end and save just that part.", "Abre un video del PC o elige uno que descargaste. Luego marca el inicio y el final y guarda solo ese fragmento.", "Ouvrez une vidéo du PC ou choisissez-en une que vous avez téléchargée. Marquez ensuite le début et la fin, puis enregistrez seulement ce passage.", "Öffne ein Video vom PC oder wähle eins, das du geladen hast. Markiere dann Anfang und Ende und speichere nur diesen Teil.", "Apri un video dal PC o scegline uno che hai scaricato. Poi segna l'inizio e la fine e salva solo quel pezzo."],
    "Abrir vídeo do PC": ["Open video from PC", "Abrir video del PC", "Ouvrir une vidéo du PC", "Video vom PC öffnen", "Apri video dal PC"],
    "caminho do arquivo no PC": ["file path on this PC", "ruta del archivo en el PC", "chemin du fichier sur le PC", "Dateipfad auf dem PC", "percorso del file sul PC"],
    "Digite o caminho do arquivo": ["Type the file path", "Escribe la ruta del archivo", "Saisissez le chemin du fichier", "Gib den Dateipfad ein", "Scrivi il percorso del file"],
    "Baixados recentemente": ["Recently downloaded", "Descargados recientemente", "Téléchargés récemment", "Kürzlich geladen", "Scaricati di recente"],
    "Tocar ou pausar (espaço)": ["Play or pause (space)", "Reproducir o pausar (espacio)", "Lire ou mettre en pause (espace)", "Abspielen oder anhalten (Leertaste)", "Riproduci o metti in pausa (spazio)"],
    "Tocar ou pausar": ["Play or pause", "Reproducir o pausar", "Lire ou mettre en pause", "Abspielen oder anhalten", "Riproduci o metti in pausa"],
    "Voltar um quadro (←)": ["Back one frame (←)", "Retroceder un fotograma (←)", "Reculer d'une image (←)", "Ein Bild zurück (←)", "Indietro di un fotogramma (←)"],
    "Avançar um quadro (→)": ["Forward one frame (→)", "Avanzar un fotograma (→)", "Avancer d'une image (→)", "Ein Bild vor (→)", "Avanti di un fotogramma (→)"],
    "Voltar um quadro": ["Back one frame", "Retroceder un fotograma", "Reculer d'une image", "Ein Bild zurück", "Indietro di un fotogramma"],
    "Avançar um quadro": ["Forward one frame", "Avanzar un fotograma", "Avancer d'une image", "Ein Bild vor", "Avanti di un fotogramma"],
    "O trecho começa onde o vídeo está agora": ["The clip starts where the video is now", "El fragmento empieza donde está el video ahora", "Le passage commence là où en est la vidéo", "Der Ausschnitt beginnt an der aktuellen Stelle", "Il pezzo inizia dal punto attuale del video"],
    "O trecho termina onde o vídeo está agora": ["The clip ends where the video is now", "El fragmento termina donde está el video ahora", "Le passage se termine là où en est la vidéo", "Der Ausschnitt endet an der aktuellen Stelle", "Il pezzo finisce al punto attuale del video"],
    "Marcar início": ["Set start", "Marcar inicio", "Début ici", "Anfang setzen", "Segna inizio"],
    "Marcar fim": ["Set end", "Marcar final", "Fin ici", "Ende setzen", "Segna fine"],
    "Marcar início aqui": ["Set start here", "Marcar inicio aquí", "Début ici", "Anfang hier setzen", "Segna inizio qui"],
    "Marcar fim aqui": ["Set end here", "Marcar final aquí", "Fin ici", "Ende hier setzen", "Segna fine qui"],
    "Toca só o trecho escolhido": ["Plays only the chosen part", "Reproduce solo el fragmento elegido", "Lit seulement le passage choisi", "Spielt nur den gewählten Teil ab", "Riproduce solo il pezzo scelto"],
    "Ver o trecho": ["Preview clip", "Ver el fragmento", "Voir le passage", "Ausschnitt ansehen", "Guarda il pezzo"],
    "Arraste as bordas azuis para escolher o trecho": ["Drag the edges to choose the part", "Arrastra los bordes para elegir el fragmento", "Faites glisser les bords pour choisir le passage", "Ziehe die Ränder, um den Teil zu wählen", "Trascina i bordi per scegliere il pezzo"],
    "Arraste as bordas para escolher o trecho. Toque na faixa para ir a um ponto.": ["Drag the edges to choose the part. Tap the strip to jump to a point.", "Arrastra los bordes para elegir el fragmento. Toca la franja para ir a un punto.", "Faites glisser les bords pour choisir le passage. Touchez la bande pour aller à un point.", "Ziehe die Ränder, um den Teil zu wählen. Tippe auf den Streifen, um zu einer Stelle zu springen.", "Trascina i bordi per scegliere il pezzo. Tocca la striscia per andare a un punto."],
    "Início": ["Start", "Inicio", "Début", "Anfang", "Inizio"],
    "Fim": ["End", "Final", "Fin", "Ende", "Fine"],
    "Duração": ["Length", "Duración", "Durée", "Dauer", "Durata"],
    "Corte": ["Cut", "Corte", "Coupe", "Schnitt", "Taglio"],
    "preciso": ["exact", "preciso", "précise", "genau", "preciso"],
    "rápido": ["fast", "rápido", "rapide", "schnell", "rapido"],
    "Som": ["Sound", "Sonido", "Son", "Ton", "Audio"],
    "com som": ["with sound", "con sonido", "avec le son", "mit Ton", "con audio"],
    "sem som": ["no sound", "sin sonido", "sans le son", "ohne Ton", "senza audio"],
    "Salvar trecho": ["Save clip", "Guardar fragmento", "Enregistrer le passage", "Ausschnitt speichern", "Salva il pezzo"],
    "Áudio: o corte é exato e mantém a qualidade original.": ["Audio: the cut is exact and keeps the original quality.", "Audio: el corte es exacto y mantiene la calidad original.", "Audio : la coupe est exacte et garde la qualité d'origine.", "Audio: Der Schnitt ist genau und behält die Originalqualität.", "Audio: il taglio è preciso e mantiene la qualità originale."],
    "Rápido: salva em segundos sem perder qualidade, mas o começo pode adiantar até alguns segundos (vai para o quadro-chave anterior).": ["Fast: saves in seconds with no quality loss, but the start may come a few seconds early (it goes to the previous keyframe).", "Rápido: guarda en segundos sin perder calidad, pero el inicio puede adelantarse unos segundos (va al fotograma clave anterior).", "Rapide : enregistre en quelques secondes sans perte de qualité, mais le début peut avancer de quelques secondes (il part de l'image clé précédente).", "Schnell: speichert in Sekunden ohne Qualitätsverlust, aber der Anfang kann ein paar Sekunden früher liegen (beim vorherigen Schlüsselbild).", "Rapido: salva in pochi secondi senza perdere qualità, ma l'inizio può anticipare di qualche secondo (parte dal fotogramma chiave precedente)."],
    "Preciso: começa e termina exatamente onde você marcou. Reconverte o vídeo para MP4, então demora um pouco mais.": ["Exact: starts and ends exactly where you marked. The video is re-encoded to MP4, so it takes a bit longer.", "Preciso: empieza y termina exactamente donde marcaste. Reconvierte el video a MP4, así que tarda un poco más.", "Précise : commence et se termine exactement là où vous avez marqué. La vidéo est réencodée en MP4, donc c'est un peu plus long.", "Genau: beginnt und endet genau an deinen Markierungen. Das Video wird neu in MP4 kodiert, das dauert etwas länger.", "Preciso: inizia e finisce esattamente dove hai segnato. Il video viene riconvertito in MP4, quindi ci vuole un po' di più."],
    "só áudio": ["audio only", "solo audio", "audio seul", "nur Audio", "solo audio"],
    "Este formato não abre direto na janela. Preparando uma prévia… {#0}%": ["This format can't play in the window directly. Preparing a preview… {0}%", "Este formato no se abre directamente en la ventana. Preparando una vista previa… {0}%", "Ce format ne s'ouvre pas directement dans la fenêtre. Préparation d'un aperçu… {0} %", "Dieses Format lässt sich im Fenster nicht direkt abspielen. Vorschau wird erstellt… {0} %", "Questo formato non si apre direttamente nella finestra. Preparo un'anteprima… {0}%"],
    "Não deu para mostrar este vídeo aqui, mas o corte funciona: use os campos de início e fim.": ["This video can't be shown here, but trimming still works: use the start and end fields.", "No se puede mostrar este video aquí, pero el corte funciona: usa los campos de inicio y final.", "Impossible d'afficher cette vidéo ici, mais la coupe fonctionne : utilisez les champs début et fin.", "Dieses Video kann hier nicht angezeigt werden, aber das Schneiden klappt: nutze die Felder Anfang und Ende.", "Non riesco a mostrare questo video qui, ma il taglio funziona: usa i campi di inizio e fine."],
    "O celular não consegue mostrar este vídeo, mas dá para cortar: digite o início e o fim abaixo.": ["The phone can't show this video, but you can still trim it: type the start and end below.", "El celular no puede mostrar este video, pero puedes recortarlo: escribe el inicio y el final abajo.", "Le téléphone ne peut pas afficher cette vidéo, mais vous pouvez la couper : saisissez le début et la fin ci-dessous.", "Das Handy kann dieses Video nicht anzeigen, du kannst es aber schneiden: gib unten Anfang und Ende ein.", "Il telefono non riesce a mostrare questo video, ma puoi tagliarlo: scrivi inizio e fine qui sotto."],
    "Use minutos:segundos, por exemplo 1:20.5": ["Use minutes:seconds, for example 1:20.5", "Usa minutos:segundos, por ejemplo 1:20.5", "Utilisez minutes:secondes, par exemple 1:20.5", "Nutze Minuten:Sekunden, zum Beispiel 1:20.5", "Usa minuti:secondi, per esempio 1:20.5"],
    "Cortando… {#0}%": ["Trimming… {0}%", "Recortando… {0}%", "Coupe… {0} %", "Wird geschnitten… {0} %", "Taglio in corso… {0}%"],
    "Preparando o vídeo…": ["Preparing the video…", "Preparando el video…", "Préparation de la vidéo…", "Video wird vorbereitet…", "Preparo il video…"],
    "✓ Salvo: {0}": ["✓ Saved: {0}", "✓ Guardado: {0}", "✓ Enregistré : {0}", "✓ Gespeichert: {0}", "✓ Salvato: {0}"],
    "✓ Salvo em {0}: {1}": ["✓ Saved to {0}: {1}", "✓ Guardado en {0}: {1}", "✓ Enregistré dans {0} : {1}", "✓ Gespeichert in {0}: {1}", "✓ Salvato in {0}: {1}"],
    "Trecho salvo em {0}": ["Clip saved to {0}", "Fragmento guardado en {0}", "Passage enregistré dans {0}", "Ausschnitt gespeichert in {0}", "Pezzo salvato in {0}"],
    "Mostrar na pasta": ["Show in folder", "Mostrar en la carpeta", "Afficher dans le dossier", "Im Ordner zeigen", "Mostra nella cartella"],
    "Trecho salvo na mesma pasta do vídeo": ["Clip saved in the same folder as the video", "Fragmento guardado en la misma carpeta del video", "Passage enregistré dans le même dossier que la vidéo", "Ausschnitt im selben Ordner wie das Video gespeichert", "Pezzo salvato nella stessa cartella del video"],
    "Corte cancelado.": ["Trim canceled.", "Corte cancelado.", "Coupe annulée.", "Schneiden abgebrochen.", "Taglio annullato."],
    "Não deu para cortar.": ["Couldn't trim.", "No se pudo recortar.", "Impossible de couper.", "Schneiden fehlgeschlagen.", "Non è stato possibile tagliare."],
    "Para cortar, clique em Abrir vídeo": ["To trim, click Open video", "Para recortar, haz clic en Abrir video", "Pour couper, cliquez sur Ouvrir une vidéo", "Zum Schneiden auf „Video öffnen“ klicken", "Per tagliare, fai clic su Apri video"],
    "Escolha um vídeo do celular (os baixados ficam em Download/Woni). Depois marque o começo e o fim e salve só esse pedaço.": ["Pick a video from your phone (downloads are in Download/Woni). Then mark the start and the end and save just that part.", "Elige un video del celular (los descargados están en Download/Woni). Luego marca el inicio y el final y guarda solo ese fragmento.", "Choisissez une vidéo du téléphone (les téléchargements sont dans Download/Woni). Marquez ensuite le début et la fin, puis enregistrez seulement ce passage.", "Wähle ein Video vom Handy (Downloads liegen in Download/Woni). Markiere dann Anfang und Ende und speichere nur diesen Teil.", "Scegli un video dal telefono (i download sono in Download/Woni). Poi segna l'inizio e la fine e salva solo quel pezzo."],
    "Escolher vídeo": ["Choose video", "Elegir video", "Choisir une vidéo", "Video wählen", "Scegli video"],
    "Trocar": ["Change", "Cambiar", "Changer", "Wechseln", "Cambia"],
    "Só funciona no app": ["Only works in the app", "Solo funciona en la app", "Fonctionne seulement dans l'app", "Geht nur in der App", "Funziona solo nell'app"]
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
