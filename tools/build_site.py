#!/usr/bin/env python3
"""Build the static NutritionKeys website from the app's own content (no trackers, no JS, no external requests).

Usage:  python3 tools/build_site.py <path to NutriKeys repo> [output dir]
Output: /<lang>/index.html, /<lang>/nutrients/*.html, /<lang>/pairings/*.html, /<lang>/hazards.html,
        /sitemap.xml, /robots.txt, /index.html (language chooser + English landing).
Legal pages (privacy/, terms/) are NOT touched. Every text comes from content/*.json of the app; nothing is invented.
Set PLAY_LIVE = True once the app is public on Google Play.
"""
import json, sys, html, os, shutil, datetime

PLAY_LIVE = False
PLAY_URL = "https://play.google.com/store/apps/details?id=app.foodkey"
BASE = "https://fcomitini99.github.io/foodkey-site"
LANGS = ["en", "fr", "it", "es", "de", "pt", "pl"]
LANGNAME = {"en": "English", "fr": "Français", "it": "Italiano", "es": "Español", "de": "Deutsch", "pt": "Português", "pl": "Polski"}
HTMLLANG = {"en": "en", "fr": "fr", "it": "it", "es": "es", "de": "de", "pt": "pt-BR", "pl": "pl"}
LEGAL = {"en": "en", "fr": "fr", "it": "it", "es": "en", "de": "en", "pt": "en", "pl": "en"}  # legal pages exist in en/fr/it only

UI = {
 "en": dict(app="NutritionKeys", tag="The nutrient guide that shows how preparation and pairings change what you get.",
   h_what="What the app does", home_intro="NutritionKeys is a source-cited guide to more than 800 foods and plants: their nutrients, and the preparation and food pairings that research has linked to higher or lower availability. Every tip names the study behind it.",
   f1="Browse by nutrient, category or need with a colour-coded index", f2="Preparation tips: raw or cooked, chopped, soaked, with fat or vitamin C", f3="Pairings that were actually studied, and ones to avoid", f4="Safety notes: drug interactions, allergens, pregnancy, toxic look-alikes, hazardous substances", f5="Nutrient values per 100 g from official food composition tables", f6="Safe food storage guide with official references", f7="Shopping list, daily and weekly meal ideas, foods you don't want left out", f8="Hide meat and fish in one tap (always free)",
   h_free="Free and premium", free_txt="The whole guide, all safety information and the storage guide are free. A single optional one-time purchase (no subscription) lifts the limits on lists and rankings and unlocks the weekly plan. We never put safety information behind a paywall.",
   h_priv="Private by design", priv_txt="No account, no ads, no analytics, no tracking. Your lists and preferences stay on your phone. This website has no cookies and no trackers either.",
   h_lang="Seven languages", play_soon="Coming soon on Google Play", play_btn="Get it on Google Play",
   nutrients="Nutrients", pairings="Pairings", hazards="Hazardous substances", privacy="Privacy policy", terms="Terms of use", home="Home",
   n_intro="Every nutrient in the app, what it does in the body according to the EU-authorised wording, and which foods contain the most (per 100 g).",
   n_roles="What it contributes to", n_cond="Condition of use", n_top="Foods richest in {n} (per 100 g)", n_claim="EU labelling thresholds", n_src="Source of: at least {s}% of the daily reference intake per 100 g. High in: at least {h}%.", n_nrv="EU daily reference value: {v} {u}.", n_roles_note="Wording of the roles follows Commission Regulation (EU) No 432/2012.", n_data="Values from USDA FoodData Central (SR Legacy). Foods are shown in the state listed in the table (raw, dry, cooked).",
   p_intro="Food combinations that research has linked to higher or lower availability of a nutrient. Each one states what was measured and links to the study.",
   p_how="How to use it", p_ev="Strength of evidence", p_sources="Sources", ev_strong="Strong: systematic reviews or several human trials", ev_moderate="Moderate: human trial", ev_preliminary="Preliminary: lab, animal, small or indirect study", e_UNLOCKS="Helps availability", e_REDUCES="Lowers availability", e_DESTROYS="Destroys it",
   h_intro="Substances that can be harmful and the foods in which they may occur. Each note has its source.", h_in="May be present in:",
   disc="NutritionKeys offers educational information, not medical advice. It does not diagnose, treat, cure or prevent any disease. If you take medication, are pregnant or breastfeeding, or have an allergy or medical condition, ask a health professional before changing your diet.",
   back="All", reviewed="Content last reviewed", upd="Same content as the app, free to read, no trackers."),
 "fr": dict(app="NutritionKeys", tag="Le guide des nutriments qui montre comment préparation et associations changent ce que vous en retirez.",
   h_what="Ce que fait l'application", home_intro="NutritionKeys est un guide sourcé de plus de 800 aliments et plantes : leurs nutriments, et les préparations et associations d'aliments que la recherche a reliées à une disponibilité plus ou moins grande. Chaque conseil cite l'étude correspondante.",
   f1="Parcourir par nutriment, catégorie ou besoin avec un index en couleurs", f2="Conseils de préparation : cru ou cuit, haché, trempé, avec un corps gras ou de la vitamine C", f3="Associations réellement étudiées, et celles à éviter", f4="Notes de sécurité : interactions médicamenteuses, allergènes, grossesse, sosies toxiques, substances dangereuses", f5="Valeurs nutritionnelles pour 100 g issues de tables de composition officielles", f6="Guide de conservation sûre des aliments avec références officielles", f7="Liste de courses, idées de repas du jour et de la semaine, aliments que vous ne voulez pas", f8="Masquer viandes et poissons d'un geste (toujours gratuit)",
   h_free="Gratuit et premium", free_txt="Tout le guide, toutes les informations de sécurité et le guide de conservation sont gratuits. Un seul achat optionnel, unique (sans abonnement), lève les limites des listes et classements et débloque le plan de la semaine. Nous ne mettons jamais l'information de sécurité derrière un paiement.",
   h_priv="Confidentiel par conception", priv_txt="Pas de compte, pas de publicité, pas d'analyse, pas de suivi. Vos listes et préférences restent sur votre téléphone. Ce site n'a ni cookies ni traceurs.",
   h_lang="Sept langues", play_soon="Bientôt sur Google Play", play_btn="Disponible sur Google Play",
   nutrients="Nutriments", pairings="Associations", hazards="Substances dangereuses", privacy="Politique de confidentialité", terms="Conditions d'utilisation", home="Accueil",
   n_intro="Tous les nutriments de l'application, ce qu'ils apportent à l'organisme selon le libellé autorisé par l'UE, et les aliments qui en contiennent le plus (pour 100 g).",
   n_roles="À quoi il contribue", n_cond="Condition d'utilisation", n_top="Aliments les plus riches en {n} (pour 100 g)", n_claim="Seuils d'étiquetage de l'UE", n_src="Source de : au moins {s} % de l'apport de référence journalier pour 100 g. Riche en : au moins {h} %.", n_nrv="Valeur de référence journalière UE : {v} {u}.", n_roles_note="Le libellé des rôles suit le règlement (UE) n° 432/2012 de la Commission.", n_data="Valeurs de USDA FoodData Central (SR Legacy). Les aliments sont présentés dans l'état indiqué par la table (cru, sec, cuit).",
   p_intro="Associations d'aliments que la recherche a reliées à une disponibilité plus ou moins grande d'un nutriment. Chacune dit ce qui a été mesuré et renvoie à l'étude.",
   p_how="Comment faire", p_ev="Niveau de preuve", p_sources="Sources", ev_strong="Fort : revues systématiques ou plusieurs essais chez l'humain", ev_moderate="Modéré : essai chez l'humain", ev_preliminary="Préliminaire : étude de laboratoire, animale, petite ou indirecte", e_UNLOCKS="Améliore la disponibilité", e_REDUCES="Réduit la disponibilité", e_DESTROYS="Le détruit",
   h_intro="Substances qui peuvent être nocives et aliments où elles peuvent se trouver. Chaque note a sa source.", h_in="Peut être présent dans :",
   disc="NutritionKeys propose une information éducative, pas un avis médical. Elle ne diagnostique, ne traite, ne guérit et ne prévient aucune maladie. Si vous prenez des médicaments, êtes enceinte ou allaitez, ou avez une allergie ou une maladie, demandez l'avis d'un professionnel de santé avant de changer d'alimentation.",
   back="Tous", reviewed="Contenu relu le", upd="Même contenu que l'application, en lecture libre, sans traceurs."),
 "it": dict(app="NutritionKeys", tag="La guida ai nutrienti che mostra come preparazione e abbinamenti cambiano ciò che ne ricavi.",
   h_what="Cosa fa l'app", home_intro="NutritionKeys è una guida con fonti a oltre 800 alimenti e piante: i loro nutrienti, e le preparazioni e gli abbinamenti che la ricerca ha collegato a una maggiore o minore disponibilità. Ogni consiglio cita lo studio che lo sostiene.",
   f1="Sfoglia per nutriente, categoria o esigenza con un indice a colori", f2="Consigli di preparazione: crudo o cotto, tritato, in ammollo, con un grasso o vitamina C", f3="Abbinamenti davvero studiati e quelli da evitare", f4="Note di sicurezza: interazioni con i farmaci, allergeni, gravidanza, sosia tossici, sostanze pericolose", f5="Valori nutrizionali per 100 g da tabelle di composizione ufficiali", f6="Guida alla conservazione sicura degli alimenti con riferimenti ufficiali", f7="Lista della spesa, idee di pasti del giorno e della settimana, alimenti che non vuoi", f8="Nascondi carne e pesce con un tocco (sempre gratis)",
   h_free="Gratis e premium", free_txt="Tutta la guida, tutte le informazioni di sicurezza e la guida alla conservazione sono gratuite. Un unico acquisto facoltativo, una tantum (nessun abbonamento), toglie i limiti a liste e classifiche e sblocca il piano settimanale. Non mettiamo mai le informazioni di sicurezza dietro un pagamento.",
   h_priv="Privata per scelta", priv_txt="Nessun account, nessuna pubblicità, nessuna analisi, nessun tracciamento. Liste e preferenze restano sul tuo telefono. Anche questo sito non ha cookie né tracker.",
   h_lang="Sette lingue", play_soon="Presto su Google Play", play_btn="Scaricala su Google Play",
   nutrients="Nutrienti", pairings="Abbinamenti", hazards="Sostanze pericolose", privacy="Informativa sulla privacy", terms="Termini di utilizzo", home="Home",
   n_intro="Tutti i nutrienti dell'app, cosa apportano all'organismo secondo la formulazione autorizzata dall'UE e quali alimenti ne contengono di più (per 100 g).",
   n_roles="A cosa contribuisce", n_cond="Condizione d'uso", n_top="Alimenti più ricchi di {n} (per 100 g)", n_claim="Soglie di etichettatura UE", n_src="Fonte di: almeno il {s} % del valore di riferimento giornaliero per 100 g. Ricco di: almeno il {h} %.", n_nrv="Valore di riferimento giornaliero UE: {v} {u}.", n_roles_note="La formulazione dei ruoli segue il regolamento (UE) n. 432/2012 della Commissione.", n_data="Valori da USDA FoodData Central (SR Legacy). Gli alimenti sono mostrati nello stato indicato dalla tabella (crudo, secco, cotto).",
   p_intro="Abbinamenti di alimenti che la ricerca ha collegato a una maggiore o minore disponibilità di un nutriente. Ognuno dice cosa è stato misurato e rimanda allo studio.",
   p_how="Come fare", p_ev="Solidità delle prove", p_sources="Fonti", ev_strong="Forte: revisioni sistematiche o più studi sull'uomo", ev_moderate="Moderata: studio sull'uomo", ev_preliminary="Preliminare: studio di laboratorio, sugli animali, piccolo o indiretto", e_UNLOCKS="Favorisce la disponibilità", e_REDUCES="Riduce la disponibilità", e_DESTROYS="La distrugge",
   h_intro="Sostanze che possono essere dannose e alimenti in cui possono trovarsi. Ogni nota ha la sua fonte.", h_in="Può essere presente in:",
   disc="NutritionKeys offre informazioni educative, non consigli medici. Non diagnostica, non tratta, non cura e non previene alcuna malattia. Se prendi farmaci, sei in gravidanza o allatti, o hai un'allergia o una condizione medica, chiedi a un professionista sanitario prima di cambiare alimentazione.",
   back="Tutti", reviewed="Contenuti rivisti il", upd="Stessi contenuti dell'app, da leggere liberamente, senza tracker."),
 "es": dict(app="NutritionKeys", tag="La guía de nutrientes que muestra cómo la preparación y las combinaciones cambian lo que obtienes.",
   h_what="Qué hace la app", home_intro="NutritionKeys es una guía con fuentes de más de 800 alimentos y plantas: sus nutrientes, y las preparaciones y combinaciones de alimentos que la investigación ha relacionado con una mayor o menor disponibilidad. Cada consejo cita el estudio que lo respalda.",
   f1="Explora por nutriente, categoría o necesidad con un índice por colores", f2="Consejos de preparación: crudo o cocinado, troceado, en remojo, con grasa o vitamina C", f3="Combinaciones realmente estudiadas y las que conviene evitar", f4="Notas de seguridad: interacciones con medicamentos, alérgenos, embarazo, parecidos tóxicos, sustancias peligrosas", f5="Valores nutricionales por 100 g de tablas oficiales de composición", f6="Guía de conservación segura de alimentos con referencias oficiales", f7="Lista de la compra, ideas de comidas del día y de la semana, alimentos que no quieres", f8="Oculta carne y pescado con un toque (siempre gratis)",
   h_free="Gratis y premium", free_txt="Toda la guía, toda la información de seguridad y la guía de conservación son gratuitas. Una única compra opcional, de pago único (sin suscripción), quita los límites de listas y clasificaciones y desbloquea el plan semanal. Nunca ponemos la información de seguridad tras un pago.",
   h_priv="Privada por diseño", priv_txt="Sin cuenta, sin anuncios, sin analítica, sin seguimiento. Tus listas y preferencias se quedan en tu teléfono. Este sitio tampoco usa cookies ni rastreadores.",
   h_lang="Siete idiomas", play_soon="Próximamente en Google Play", play_btn="Disponible en Google Play",
   nutrients="Nutrientes", pairings="Combinaciones", hazards="Sustancias peligrosas", privacy="Política de privacidad", terms="Condiciones de uso", home="Inicio",
   n_intro="Todos los nutrientes de la app, qué aportan al organismo según la redacción autorizada por la UE y qué alimentos contienen más (por 100 g).",
   n_roles="A qué contribuye", n_cond="Condición de uso", n_top="Alimentos más ricos en {n} (por 100 g)", n_claim="Umbrales de etiquetado de la UE", n_src="Fuente de: al menos el {s} % de la ingesta de referencia diaria por 100 g. Alto contenido: al menos el {h} %.", n_nrv="Valor de referencia diario de la UE: {v} {u}.", n_roles_note="La redacción de las funciones sigue el Reglamento (UE) n.º 432/2012 de la Comisión.", n_data="Valores de USDA FoodData Central (SR Legacy). Los alimentos se muestran en el estado indicado por la tabla (crudo, seco, cocinado).",
   p_intro="Combinaciones de alimentos que la investigación ha relacionado con una mayor o menor disponibilidad de un nutriente. Cada una dice qué se midió y enlaza con el estudio.",
   p_how="Cómo hacerlo", p_ev="Solidez de la evidencia", p_sources="Fuentes", ev_strong="Fuerte: revisiones sistemáticas o varios ensayos en humanos", ev_moderate="Moderada: ensayo en humanos", ev_preliminary="Preliminar: estudio de laboratorio, con animales, pequeño o indirecto", e_UNLOCKS="Favorece la disponibilidad", e_REDUCES="Reduce la disponibilidad", e_DESTROYS="Lo destruye",
   h_intro="Sustancias que pueden ser nocivas y los alimentos en los que pueden aparecer. Cada nota tiene su fuente.", h_in="Puede estar presente en:",
   disc="NutritionKeys ofrece información educativa, no asesoramiento médico. No diagnostica, trata, cura ni previene ninguna enfermedad. Si tomas medicamentos, estás embarazada o das el pecho, o tienes una alergia o una afección médica, consulta a un profesional de la salud antes de cambiar tu alimentación.",
   back="Todos", reviewed="Contenido revisado el", upd="El mismo contenido que la app, de lectura libre, sin rastreadores."),
 "de": dict(app="NutritionKeys", tag="Der Nährstoff-Ratgeber, der zeigt, wie Zubereitung und Kombinationen verändern, was du aufnimmst.",
   h_what="Was die App kann", home_intro="NutritionKeys ist ein Ratgeber mit Quellenangaben zu über 800 Lebensmitteln und Pflanzen: ihre Nährstoffe sowie die Zubereitungen und Kombinationen, die die Forschung mit höherer oder geringerer Verfügbarkeit verbunden hat. Jeder Tipp nennt die zugrunde liegende Studie.",
   f1="Nach Nährstoff, Kategorie oder Bedarf stöbern, mit farbigem Index", f2="Zubereitungstipps: roh oder gekocht, zerkleinert, eingeweicht, mit Fett oder Vitamin C", f3="Tatsächlich untersuchte Kombinationen und solche, die man meiden sollte", f4="Sicherheitshinweise: Wechselwirkungen mit Medikamenten, Allergene, Schwangerschaft, giftige Verwechslungen, Schadstoffe", f5="Nährwerte pro 100 g aus amtlichen Nährwerttabellen", f6="Ratgeber zur sicheren Lagerung von Lebensmitteln mit amtlichen Quellen", f7="Einkaufsliste, Ideen für Tage und Wochen, Lebensmittel, die du nicht möchtest", f8="Fleisch und Fisch mit einem Tipp ausblenden (immer kostenlos)",
   h_free="Kostenlos und Premium", free_txt="Der gesamte Ratgeber, alle Sicherheitsinformationen und der Lagerungsratgeber sind kostenlos. Ein einziger optionaler Einmalkauf (kein Abo) hebt die Grenzen bei Listen und Ranglisten auf und schaltet den Wochenplan frei. Sicherheitsinformationen stellen wir nie hinter eine Bezahlschranke.",
   h_priv="Privatsphäre von Anfang an", priv_txt="Kein Konto, keine Werbung, keine Analyse, kein Tracking. Listen und Einstellungen bleiben auf deinem Telefon. Auch diese Website verwendet weder Cookies noch Tracker.",
   h_lang="Sieben Sprachen", play_soon="Bald bei Google Play", play_btn="Bei Google Play laden",
   nutrients="Nährstoffe", pairings="Kombinationen", hazards="Schadstoffe", privacy="Datenschutzerklärung", terms="Nutzungsbedingungen", home="Start",
   n_intro="Alle Nährstoffe der App, was sie im Körper nach dem EU-zugelassenen Wortlaut beitragen und welche Lebensmittel am meisten enthalten (pro 100 g).",
   n_roles="Wozu er beiträgt", n_cond="Verwendungsbedingung", n_top="Lebensmittel mit dem meisten {n} (pro 100 g)", n_claim="EU-Kennzeichnungsschwellen", n_src="Quelle von: mindestens {s} % der empfohlenen Tageszufuhr pro 100 g. Hoher Gehalt: mindestens {h} %.", n_nrv="EU-Referenzwert pro Tag: {v} {u}.", n_roles_note="Der Wortlaut der Rollen folgt der Verordnung (EU) Nr. 432/2012 der Kommission.", n_data="Werte aus USDA FoodData Central (SR Legacy). Lebensmittel werden im Zustand der Tabelle gezeigt (roh, trocken, gekocht).",
   p_intro="Lebensmittelkombinationen, die die Forschung mit höherer oder geringerer Verfügbarkeit eines Nährstoffs verbunden hat. Jede nennt, was gemessen wurde, und verweist auf die Studie.",
   p_how="So geht's", p_ev="Stärke der Evidenz", p_sources="Quellen", ev_strong="Stark: systematische Übersichten oder mehrere Studien am Menschen", ev_moderate="Mittel: Studie am Menschen", ev_preliminary="Vorläufig: Labor-, Tier-, kleine oder indirekte Studie", e_UNLOCKS="Verbessert die Verfügbarkeit", e_REDUCES="Verringert die Verfügbarkeit", e_DESTROYS="Zerstört ihn",
   h_intro="Stoffe, die schädlich sein können, und die Lebensmittel, in denen sie vorkommen können. Jede Notiz hat ihre Quelle.", h_in="Kann enthalten sein in:",
   disc="NutritionKeys ist Bildungsinformation, keine medizinische Beratung. Die App diagnostiziert, behandelt, heilt oder verhindert keine Krankheit. Wenn du Medikamente nimmst, schwanger bist oder stillst oder eine Allergie oder Erkrankung hast, frage vor einer Ernährungsumstellung medizinisches Fachpersonal.",
   back="Alle", reviewed="Inhalt zuletzt geprüft am", upd="Gleiche Inhalte wie in der App, frei lesbar, ohne Tracker."),
 "pt": dict(app="NutritionKeys", tag="O guia de nutrientes que mostra como o preparo e as combinações mudam o que você aproveita.",
   h_what="O que o app faz", home_intro="O NutritionKeys é um guia com fontes sobre mais de 800 alimentos e plantas: seus nutrientes, e os preparos e as combinações de alimentos que a pesquisa relacionou a maior ou menor disponibilidade. Cada dica cita o estudo por trás.",
   f1="Explore por nutriente, categoria ou necessidade com um índice por cores", f2="Dicas de preparo: cru ou cozido, picado, de molho, com gordura ou vitamina C", f3="Combinações realmente estudadas e as que convém evitar", f4="Notas de segurança: interações com medicamentos, alérgenos, gravidez, sósias tóxicos, substâncias perigosas", f5="Valores nutricionais por 100 g de tabelas oficiais de composição", f6="Guia de armazenamento seguro de alimentos com referências oficiais", f7="Lista de compras, ideias de refeições do dia e da semana, alimentos que você não quer", f8="Oculte carne e peixe com um toque (sempre grátis)",
   h_free="Grátis e premium", free_txt="Todo o guia, todas as informações de segurança e o guia de armazenamento são gratuitos. Uma única compra opcional, paga uma vez (sem assinatura), remove os limites de listas e rankings e libera o plano semanal. Nunca colocamos informação de segurança atrás de pagamento.",
   h_priv="Privado por projeto", priv_txt="Sem conta, sem anúncios, sem análise, sem rastreamento. Suas listas e preferências ficam no seu telefone. Este site também não usa cookies nem rastreadores.",
   h_lang="Sete idiomas", play_soon="Em breve no Google Play", play_btn="Disponível no Google Play",
   nutrients="Nutrientes", pairings="Combinações", hazards="Substâncias perigosas", privacy="Política de privacidade", terms="Termos de uso", home="Início",
   n_intro="Todos os nutrientes do app, o que contribuem para o organismo segundo a redação autorizada pela UE e quais alimentos contêm mais (por 100 g).",
   n_roles="Para que contribui", n_cond="Condição de uso", n_top="Alimentos mais ricos em {n} (por 100 g)", n_claim="Limites de rotulagem da UE", n_src="Fonte de: pelo menos {s} % da ingestão de referência diária por 100 g. Alto teor: pelo menos {h} %.", n_nrv="Valor de referência diário da UE: {v} {u}.", n_roles_note="A redação das funções segue o Regulamento (UE) n.º 432/2012 da Comissão.", n_data="Valores do USDA FoodData Central (SR Legacy). Os alimentos aparecem no estado indicado pela tabela (cru, seco, cozido).",
   p_intro="Combinações de alimentos que a pesquisa relacionou a maior ou menor disponibilidade de um nutriente. Cada uma diz o que foi medido e leva ao estudo.",
   p_how="Como fazer", p_ev="Força da evidência", p_sources="Fontes", ev_strong="Forte: revisões sistemáticas ou vários ensaios em humanos", ev_moderate="Moderada: ensaio em humanos", ev_preliminary="Preliminar: estudo de laboratório, com animais, pequeno ou indireto", e_UNLOCKS="Favorece a disponibilidade", e_REDUCES="Reduz a disponibilidade", e_DESTROYS="Destrói",
   h_intro="Substâncias que podem ser nocivas e os alimentos em que podem ocorrer. Cada nota tem sua fonte.", h_in="Pode estar presente em:",
   disc="O NutritionKeys é informação educativa, não aconselhamento médico. Não diagnostica, trata, cura nem previne nenhuma doença. Se você toma medicamentos, está grávida ou amamentando, ou tem alergia ou condição médica, consulte um profissional de saúde antes de mudar a alimentação.",
   back="Todos", reviewed="Conteúdo revisado em", upd="O mesmo conteúdo do app, de leitura livre, sem rastreadores."),
 "pl": dict(app="NutritionKeys", tag="Przewodnik po składnikach odżywczych, który pokazuje, jak przygotowanie i zestawienia zmieniają to, co z jedzenia otrzymujesz.",
   h_what="Co robi aplikacja", home_intro="NutritionKeys to przewodnik z podanymi źródłami po ponad 800 produktach i roślinach: ich składnikach oraz sposobach przygotowania i zestawieniach, które badania wiążą z większą lub mniejszą dostępnością. Każda wskazówka podaje badanie, na którym się opiera.",
   f1="Przeglądaj według składnika, kategorii lub potrzeby z kolorowym indeksem", f2="Wskazówki przygotowania: na surowo czy gotowane, rozdrobnione, namoczone, z tłuszczem lub witaminą C", f3="Zestawienia, które faktycznie zbadano, i te, których lepiej unikać", f4="Uwagi o bezpieczeństwie: interakcje z lekami, alergeny, ciąża, trujące sobowtóry, substancje niebezpieczne", f5="Wartości odżywcze na 100 g z oficjalnych tabel składu", f6="Przewodnik bezpiecznego przechowywania żywności z oficjalnymi źródłami", f7="Lista zakupów, pomysły na posiłki na dzień i tydzień, produkty, których nie chcesz", f8="Ukryj mięso i ryby jednym dotknięciem (zawsze bezpłatnie)",
   h_free="Bezpłatnie i premium", free_txt="Cały przewodnik, wszystkie informacje o bezpieczeństwie i poradnik przechowywania są bezpłatne. Jeden opcjonalny zakup jednorazowy (bez subskrypcji) znosi limity list i rankingów oraz odblokowuje plan tygodniowy. Informacji o bezpieczeństwie nigdy nie chowamy za opłatą.",
   h_priv="Prywatność od początku", priv_txt="Bez konta, bez reklam, bez analityki, bez śledzenia. Listy i ustawienia zostają na Twoim telefonie. Ta strona również nie używa plików cookie ani śledzących skryptów.",
   h_lang="Siedem języków", play_soon="Wkrótce w Google Play", play_btn="Pobierz z Google Play",
   nutrients="Składniki", pairings="Zestawienia", hazards="Substancje niebezpieczne", privacy="Polityka prywatności", terms="Warunki korzystania", home="Start",
   n_intro="Wszystkie składniki z aplikacji, do czego przyczyniają się w organizmie według sformułowań dopuszczonych w UE oraz które produkty zawierają ich najwięcej (na 100 g).",
   n_roles="Do czego się przyczynia", n_cond="Warunek stosowania", n_top="Produkty najbogatsze w: {n} (na 100 g)", n_claim="Progi znakowania w UE", n_src="Źródło: co najmniej {s} % referencyjnej dziennej wartości na 100 g. Wysoka zawartość: co najmniej {h} %.", n_nrv="Referencyjna wartość dzienna w UE: {v} {u}.", n_roles_note="Sformułowania funkcji zgodne z rozporządzeniem Komisji (UE) nr 432/2012.", n_data="Wartości z USDA FoodData Central (SR Legacy). Produkty pokazano w stanie podanym w tabeli (surowe, suche, gotowane).",
   p_intro="Zestawienia produktów, które badania wiążą z większą lub mniejszą dostępnością składnika. Każde mówi, co zmierzono, i odsyła do badania.",
   p_how="Jak to zrobić", p_ev="Siła dowodów", p_sources="Źródła", ev_strong="Silne: przeglądy systematyczne lub kilka badań na ludziach", ev_moderate="Umiarkowane: badanie na ludziach", ev_preliminary="Wstępne: badanie laboratoryjne, na zwierzętach, małe lub pośrednie", e_UNLOCKS="Zwiększa dostępność", e_REDUCES="Zmniejsza dostępność", e_DESTROYS="Niszczy go",
   h_intro="Substancje, które mogą szkodzić, i produkty, w których mogą występować. Każda uwaga ma swoje źródło.", h_in="Może występować w:",
   disc="NutritionKeys to informacja edukacyjna, nie porada medyczna. Nie diagnozuje, nie leczy i nie zapobiega żadnej chorobie. Jeśli przyjmujesz leki, jesteś w ciąży lub karmisz piersią albo masz alergię lub chorobę, skonsultuj się z pracownikiem ochrony zdrowia przed zmianą diety.",
   back="Wszystkie", reviewed="Treść ostatnio sprawdzona", upd="Ta sama treść co w aplikacji, do swobodnego czytania, bez skryptów śledzących."),
}


# Labels for food pages and the FAQ (tab names match the app's strings.xml)
FUI = {
 "en": dict(foods="Foods", foods_intro="The foods with the most content in the app, with what is known about their nutrients, preparation and safety. Same text as in the app, every claim with its source.", faq="FAQ", sci="Scientific name", props="Properties", prep="Preparation", safety="Safety", nutr="Nutrition per 100 g", allerg="Allergens (EU list of 14)", contains="Contains", varies="Varies with brand or recipe", pair="Pairings", haz="Hazardous substances page", value_src="Source of values", state="State", sources="Sources", ev="Evidence", more="More in the app"),
 "fr": dict(foods="Aliments", foods_intro="Les aliments les plus complets de l'application, avec ce que l'on sait de leurs nutriments, de leur préparation et de leur sécurité. Même texte que dans l'application, chaque affirmation avec sa source.", faq="FAQ", sci="Nom scientifique", props="Propriétés", prep="Préparation", safety="Sécurité", nutr="Nutrition pour 100 g", allerg="Allergènes (liste UE de 14)", contains="Contient", varies="Variable selon la marque ou la recette", pair="Associations", haz="Page des substances dangereuses", value_src="Source des valeurs", state="État", sources="Sources", ev="Preuves", more="Plus dans l'application"),
 "it": dict(foods="Alimenti", foods_intro="Gli alimenti più completi dell'app, con ciò che si sa su nutrienti, preparazione e sicurezza. Stesso testo dell'app, ogni affermazione con la sua fonte.", faq="FAQ", sci="Nome scientifico", props="Proprietà", prep="Preparazione", safety="Sicurezza", nutr="Nutrizione per 100 g", allerg="Allergeni (elenco UE di 14)", contains="Contiene", varies="Varia con marca o ricetta", pair="Abbinamenti", haz="Pagina delle sostanze pericolose", value_src="Fonte dei valori", state="Stato", sources="Fonti", ev="Prove", more="Di più nell'app"),
 "es": dict(foods="Alimentos", foods_intro="Los alimentos con más contenido en la app, con lo que se sabe de sus nutrientes, preparación y seguridad. El mismo texto que en la app, cada afirmación con su fuente.", faq="Preguntas frecuentes", sci="Nombre científico", props="Propiedades", prep="Preparación", safety="Seguridad", nutr="Nutrición por 100 g", allerg="Alérgenos (lista UE de 14)", contains="Contiene", varies="Varía según marca o receta", pair="Combinaciones", haz="Página de sustancias peligrosas", value_src="Fuente de los valores", state="Estado", sources="Fuentes", ev="Evidencia", more="Más en la app"),
 "de": dict(foods="Lebensmittel", foods_intro="Die Lebensmittel mit den meisten Inhalten in der App, mit dem Wissensstand zu Nährstoffen, Zubereitung und Sicherheit. Derselbe Text wie in der App, jede Aussage mit Quelle.", faq="FAQ", sci="Wissenschaftlicher Name", props="Eigenschaften", prep="Zubereitung", safety="Sicherheit", nutr="Nährwerte pro 100 g", allerg="Allergene (EU-Liste mit 14)", contains="Enthält", varies="Je nach Marke oder Rezept", pair="Kombinationen", haz="Seite Schadstoffe", value_src="Quelle der Werte", state="Zustand", sources="Quellen", ev="Evidenz", more="Mehr in der App"),
 "pt": dict(foods="Alimentos", foods_intro="Os alimentos com mais conteúdo no app, com o que se sabe sobre nutrientes, preparo e segurança. O mesmo texto do app, cada afirmação com sua fonte.", faq="Perguntas frequentes", sci="Nome científico", props="Propriedades", prep="Preparo", safety="Segurança", nutr="Nutrição por 100 g", allerg="Alérgenos (lista da UE com 14)", contains="Contém", varies="Varia conforme marca ou receita", pair="Combinações", haz="Página de substâncias perigosas", value_src="Fonte dos valores", state="Estado", sources="Fontes", ev="Evidência", more="Mais no app"),
 "pl": dict(foods="Produkty", foods_intro="Produkty z największą ilością treści w aplikacji, z tym, co wiadomo o ich składnikach, przygotowaniu i bezpieczeństwie. Ten sam tekst co w aplikacji, każde twierdzenie ze źródłem.", faq="FAQ", sci="Nazwa naukowa", props="Właściwości", prep="Przygotowanie", safety="Bezpieczeństwo", nutr="Wartości odżywcze na 100 g", allerg="Alergeny (lista UE, 14)", contains="Zawiera", varies="Zależy od marki lub przepisu", pair="Połączenia", haz="Strona substancji niebezpiecznych", value_src="Źródło wartości", state="Stan", sources="Źródła", ev="Dowody", more="Więcej w aplikacji"),
}

# FAQ: answers restate what the app and its content already say (no new claims)
FAQ = {
 "en": [("What is NutritionKeys?", "A source-cited guide to foods and plants: their nutrients, and the preparation and food pairings that research has linked to higher or lower availability. Every tip names the study behind it."),
        ("Is it free?", "The whole guide, all safety information and the storage guide are free. A single optional one-time purchase (no subscription) lifts the limits on lists and rankings and unlocks the weekly plan. Safety information is never behind a paywall."),
        ("Where do the nutrient values come from?", "From official food composition tables, such as USDA FoodData Central, Ciqual, UK CoFID, the Japanese MEXT tables and the Norwegian Matvaretabellen. The table row used is named for each food, and a missing value is left empty, never estimated."),
        ("Does the app give medical advice?", "No. It offers educational information. It does not diagnose, treat, cure or prevent any disease. If you take medication, are pregnant or breastfeeding, or have an allergy or medical condition, ask a health professional before changing your diet."),
        ("What data does the app collect?", "None. No account, no ads, no analytics, no tracking. Your lists and preferences stay on your phone. This website has no cookies and no trackers either."),
        ("What do the evidence levels mean?", "Strong: systematic reviews or several human trials. Moderate: a human trial. Preliminary: a lab, animal, small or indirect study. Wording never goes beyond what the study measured."),
        ("Which languages are available?", "English, French, Italian, Spanish, German, Portuguese (Brazil) and Polish.")],
 "fr": [("Qu'est-ce que NutritionKeys ?", "Un guide sourcé d'aliments et de plantes : leurs nutriments, et les préparations et associations d'aliments que la recherche a reliées à une disponibilité plus ou moins grande. Chaque conseil cite l'étude correspondante."),
        ("L'application est-elle gratuite ?", "Tout le guide, toutes les informations de sécurité et le guide de conservation sont gratuits. Un seul achat optionnel, unique (sans abonnement), lève les limites des listes et classements et débloque le plan de la semaine. L'information de sécurité n'est jamais payante."),
        ("D'où viennent les valeurs nutritionnelles ?", "De tables officielles de composition des aliments, comme USDA FoodData Central, Ciqual, CoFID britannique, les tables japonaises MEXT et la Matvaretabellen norvégienne. La ligne de table utilisée est indiquée pour chaque aliment ; une valeur absente reste vide, jamais estimée."),
        ("L'application donne-t-elle des conseils médicaux ?", "Non. Elle propose une information éducative. Elle ne diagnostique, ne traite, ne guérit et ne prévient aucune maladie. Si vous prenez des médicaments, êtes enceinte ou allaitez, ou avez une allergie ou une maladie, demandez l'avis d'un professionnel de santé avant de changer d'alimentation."),
        ("Quelles données l'application collecte-t-elle ?", "Aucune. Pas de compte, pas de publicité, pas d'analyse, pas de suivi. Vos listes et préférences restent sur votre téléphone. Ce site n'a ni cookies ni traceurs."),
        ("Que signifient les niveaux de preuve ?", "Fort : revues systématiques ou plusieurs essais chez l'humain. Modéré : un essai chez l'humain. Préliminaire : étude de laboratoire, animale, petite ou indirecte. Le texte ne va jamais au-delà de ce que l'étude a mesuré."),
        ("Quelles langues sont disponibles ?", "Anglais, français, italien, espagnol, allemand, portugais (Brésil) et polonais.")],
 "it": [("Cos'è NutritionKeys?", "Una guida con fonti ad alimenti e piante: i loro nutrienti, e le preparazioni e gli abbinamenti che la ricerca ha collegato a una maggiore o minore disponibilità. Ogni consiglio cita lo studio che lo sostiene."),
        ("È gratuita?", "Tutta la guida, tutte le informazioni di sicurezza e la guida alla conservazione sono gratuite. Un unico acquisto facoltativo, una tantum (nessun abbonamento), toglie i limiti a liste e classifiche e sblocca il piano settimanale. Le informazioni di sicurezza non sono mai a pagamento."),
        ("Da dove vengono i valori nutrizionali?", "Da tabelle ufficiali di composizione degli alimenti, come USDA FoodData Central, Ciqual, il CoFID britannico, le tabelle giapponesi MEXT e la Matvaretabellen norvegese. Per ogni alimento è indicata la riga di tabella usata; un valore mancante resta vuoto, mai stimato."),
        ("L'app dà consigli medici?", "No. Offre informazioni educative. Non diagnostica, non tratta, non cura e non previene alcuna malattia. Se prendi farmaci, sei in gravidanza o allatti, o hai un'allergia o una condizione medica, chiedi a un professionista sanitario prima di cambiare alimentazione."),
        ("Quali dati raccoglie l'app?", "Nessuno. Nessun account, nessuna pubblicità, nessuna analisi, nessun tracciamento. Liste e preferenze restano sul tuo telefono. Anche questo sito non ha cookie né tracker."),
        ("Cosa significano i livelli di prova?", "Forte: revisioni sistematiche o più studi sull'uomo. Moderata: uno studio sull'uomo. Preliminare: studio di laboratorio, sugli animali, piccolo o indiretto. Il testo non va mai oltre ciò che lo studio ha misurato."),
        ("Quali lingue sono disponibili?", "Inglese, francese, italiano, spagnolo, tedesco, portoghese (Brasile) e polacco.")],
 "es": [("¿Qué es NutritionKeys?", "Una guía con fuentes de alimentos y plantas: sus nutrientes, y las preparaciones y combinaciones que la investigación ha relacionado con una mayor o menor disponibilidad. Cada consejo cita el estudio que lo respalda."),
        ("¿Es gratis?", "Toda la guía, toda la información de seguridad y la guía de conservación son gratuitas. Una única compra opcional, de pago único (sin suscripción), quita los límites de listas y clasificaciones y desbloquea el plan semanal. La información de seguridad nunca es de pago."),
        ("¿De dónde salen los valores nutricionales?", "De tablas oficiales de composición de alimentos, como USDA FoodData Central, Ciqual, el CoFID británico, las tablas japonesas MEXT y la Matvaretabellen noruega. Para cada alimento se indica la fila de la tabla usada; un valor ausente queda vacío, nunca estimado."),
        ("¿La app da consejos médicos?", "No. Ofrece información educativa. No diagnostica, trata, cura ni previene ninguna enfermedad. Si tomas medicamentos, estás embarazada o das el pecho, o tienes una alergia o una afección médica, consulta a un profesional de la salud antes de cambiar tu alimentación."),
        ("¿Qué datos recoge la app?", "Ninguno. Sin cuenta, sin anuncios, sin analítica, sin seguimiento. Tus listas y preferencias se quedan en tu teléfono. Este sitio tampoco usa cookies ni rastreadores."),
        ("¿Qué significan los niveles de evidencia?", "Fuerte: revisiones sistemáticas o varios ensayos en humanos. Moderada: un ensayo en humanos. Preliminar: estudio de laboratorio, con animales, pequeño o indirecto. El texto nunca va más allá de lo que el estudio midió."),
        ("¿Qué idiomas hay?", "Inglés, francés, italiano, español, alemán, portugués (Brasil) y polaco.")],
 "de": [("Was ist NutritionKeys?", "Ein Ratgeber mit Quellenangaben zu Lebensmitteln und Pflanzen: ihre Nährstoffe sowie die Zubereitungen und Kombinationen, die die Forschung mit höherer oder geringerer Verfügbarkeit verbunden hat. Jeder Tipp nennt die zugrunde liegende Studie."),
        ("Ist die App kostenlos?", "Der gesamte Ratgeber, alle Sicherheitsinformationen und der Lagerungsratgeber sind kostenlos. Ein einziger optionaler Einmalkauf (kein Abo) hebt die Grenzen bei Listen und Ranglisten auf und schaltet den Wochenplan frei. Sicherheitsinformationen stehen nie hinter einer Bezahlschranke."),
        ("Woher stammen die Nährwerte?", "Aus amtlichen Nährwerttabellen, etwa USDA FoodData Central, Ciqual, dem britischen CoFID, den japanischen MEXT-Tabellen und der norwegischen Matvaretabellen. Für jedes Lebensmittel ist die verwendete Tabellenzeile genannt; ein fehlender Wert bleibt leer und wird nie geschätzt."),
        ("Gibt die App medizinischen Rat?", "Nein. Sie bietet Bildungsinformation. Sie diagnostiziert, behandelt, heilt oder verhindert keine Krankheit. Wenn du Medikamente nimmst, schwanger bist oder stillst oder eine Allergie oder Erkrankung hast, frage vor einer Ernährungsumstellung medizinisches Fachpersonal."),
        ("Welche Daten sammelt die App?", "Keine. Kein Konto, keine Werbung, keine Analyse, kein Tracking. Listen und Einstellungen bleiben auf deinem Telefon. Auch diese Website verwendet weder Cookies noch Tracker."),
        ("Was bedeuten die Evidenzstufen?", "Stark: systematische Übersichten oder mehrere Studien am Menschen. Mittel: eine Studie am Menschen. Vorläufig: Labor-, Tier-, kleine oder indirekte Studie. Der Text geht nie über das hinaus, was die Studie gemessen hat."),
        ("Welche Sprachen gibt es?", "Englisch, Französisch, Italienisch, Spanisch, Deutsch, Portugiesisch (Brasilien) und Polnisch.")],
 "pt": [("O que é o NutritionKeys?", "Um guia com fontes sobre alimentos e plantas: seus nutrientes, e os preparos e as combinações que a pesquisa relacionou a maior ou menor disponibilidade. Cada dica cita o estudo por trás."),
        ("É grátis?", "Todo o guia, todas as informações de segurança e o guia de armazenamento são gratuitos. Uma única compra opcional, paga uma vez (sem assinatura), remove os limites de listas e rankings e libera o plano semanal. Informação de segurança nunca fica atrás de pagamento."),
        ("De onde vêm os valores nutricionais?", "De tabelas oficiais de composição de alimentos, como USDA FoodData Central, Ciqual, o CoFID britânico, as tabelas japonesas MEXT e a Matvaretabellen norueguesa. A linha da tabela usada é indicada para cada alimento; um valor ausente fica vazio, nunca estimado."),
        ("O app dá aconselhamento médico?", "Não. Oferece informação educativa. Não diagnostica, trata, cura nem previne nenhuma doença. Se você toma medicamentos, está grávida ou amamentando, ou tem alergia ou condição médica, consulte um profissional de saúde antes de mudar a alimentação."),
        ("Que dados o app coleta?", "Nenhum. Sem conta, sem anúncios, sem análise, sem rastreamento. Suas listas e preferências ficam no seu telefone. Este site também não usa cookies nem rastreadores."),
        ("O que significam os níveis de evidência?", "Forte: revisões sistemáticas ou vários ensaios em humanos. Moderada: um ensaio em humanos. Preliminar: estudo de laboratório, com animais, pequeno ou indireto. O texto nunca vai além do que o estudo mediu."),
        ("Quais idiomas existem?", "Inglês, francês, italiano, espanhol, alemão, português (Brasil) e polonês.")],
 "pl": [("Czym jest NutritionKeys?", "To przewodnik z podanymi źródłami po produktach i roślinach: ich składnikach oraz sposobach przygotowania i zestawieniach, które badania wiążą z większą lub mniejszą dostępnością. Każda wskazówka podaje badanie, na którym się opiera."),
        ("Czy jest bezpłatna?", "Cały przewodnik, wszystkie informacje o bezpieczeństwie i poradnik przechowywania są bezpłatne. Jeden opcjonalny zakup jednorazowy (bez subskrypcji) znosi limity list i rankingów oraz odblokowuje plan tygodniowy. Informacje o bezpieczeństwie nigdy nie są płatne."),
        ("Skąd pochodzą wartości odżywcze?", "Z oficjalnych tabel składu żywności, takich jak USDA FoodData Central, Ciqual, brytyjska CoFID, japońskie tabele MEXT i norweska Matvaretabellen. Przy każdym produkcie podano użyty wiersz tabeli; brakująca wartość zostaje pusta i nigdy nie jest szacowana."),
        ("Czy aplikacja daje porady medyczne?", "Nie. Oferuje informacje edukacyjne. Nie diagnozuje, nie leczy i nie zapobiega żadnej chorobie. Jeśli przyjmujesz leki, jesteś w ciąży lub karmisz piersią albo masz alergię lub chorobę, skonsultuj się z pracownikiem ochrony zdrowia przed zmianą diety."),
        ("Jakie dane zbiera aplikacja?", "Żadnych. Bez konta, bez reklam, bez analityki, bez śledzenia. Listy i ustawienia zostają na Twoim telefonie. Ta strona również nie używa plików cookie ani śledzących skryptów."),
        ("Co oznaczają poziomy dowodów?", "Silne: przeglądy systematyczne lub kilka badań na ludziach. Umiarkowane: badanie na ludziach. Wstępne: badanie laboratoryjne, na zwierzętach, małe lub pośrednie. Tekst nigdy nie wykracza poza to, co zmierzono w badaniu."),
        ("Jakie języki są dostępne?", "Angielski, francuski, włoski, hiszpański, niemiecki, portugalski (Brazylia) i polski.")],
}
FOOD_COUNT = 100
# the most commonly eaten foods first (those that exist in the content), then the foods with the most sourced content
POPULAR = "broccoli spinach kale carrot tomato potato sweet_potato onion garlic cabbage cauliflower beetroot pumpkin zucchini eggplant bell_pepper cucumber lettuce mushroom avocado apple banana orange lemon strawberry blueberry grape pear peach kiwi mango pineapple watermelon lentils chickpeas black_beans kidney_beans soybeans tofu tempeh peas green_beans rice oats quinoa pasta wholemeal_bread buckwheat barley sweet_corn almond walnut peanut cashew hazelnut chia_seeds flaxseed sesame pumpkin_seeds sunflower_seeds egg milk yogurt parmesan butter olive_oil salmon tuna sardine cod shrimp chicken beef pork turkey ginger turmeric cinnamon parsley basil green_tea black_tea coffee cocoa honey dark_chocolate leek celery asparagus artichoke fennel radish brussels_sprouts pomegranate cherry plum apricot fig dates coconut lamb oregano tahini miso kefir mackerel".split()
FOOD_NUTR = ["energy", "protein", "carbohydrates", "sugars", "fat", "saturated_fat", "fiber", "sodium"]

CSS = """:root{--g:#2e6b3f;--bg:#fbfaf6;--ink:#1c2b22;--mut:#5b6b60;--card:#fff;--line:#dfe6dc}
*{box-sizing:border-box}body{margin:0;font:17px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--bg)}
header,main,footer{max-width:820px;margin:0 auto;padding:0 18px}header{padding-top:18px;padding-bottom:10px;display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;justify-content:space-between}
.brand{font-weight:700;color:var(--g);text-decoration:none;font-size:1.15rem}nav a,.langs a{margin-right:14px;color:var(--g)}.langs{font-size:.9rem}
h1{color:var(--g);line-height:1.2;margin:.6em 0 .3em}h2{margin-top:1.8em;font-size:1.2rem}a{color:var(--g)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;padding:0;list-style:none}.grid li{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}
.btn{display:inline-block;background:var(--g);color:#fff;padding:10px 18px;border-radius:10px;text-decoration:none;font-weight:600}.soon{display:inline-block;border:1px dashed var(--g);padding:10px 18px;border-radius:10px;color:var(--g)}
.tag{font-size:.82rem;color:var(--mut)}.ev{display:inline-block;font-size:.8rem;padding:2px 10px;border-radius:99px;border:1px solid var(--line);background:#eef3ec}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left}td.n{text-align:right;white-space:nowrap}
.disc{font-size:.85rem;color:var(--mut);border-top:1px solid var(--line);margin-top:2.5em;padding-top:12px}footer{padding-bottom:40px;font-size:.9rem}ul.l{padding-left:20px}
@media (prefers-color-scheme:dark){:root{--bg:#111a14;--ink:#e8efe9;--mut:#9fb0a4;--card:#18241c;--line:#2a3a2f;--g:#7fcf94}.btn{color:#0b1a10}.ev{background:#1d2c22}}
"""

def e(s): return html.escape(str(s), quote=True)
def L(d, lang):
    if not isinstance(d, dict): return d or ""
    return d.get(lang) or d.get("en") or ""

def fmt(v):
    if v >= 100: return f"{v:.0f}"
    if v >= 10: return f"{v:.1f}".rstrip("0").rstrip(".")
    return f"{v:.2f}".rstrip("0").rstrip(".")

def page(lang, path, title, desc, body, alt=None):
    """path relative to site root, e.g. 'fr/nutrients/iron.html'. alt: {lang: path} for hreflang."""
    u = UI[lang]
    depth = path.count("/")
    root = "../" * depth
    hl = ""
    if alt:
        for l, p in alt.items(): hl += f'<link rel="alternate" hreflang="{HTMLLANG[l]}" href="{BASE}/{p}">\n'
        hl += f'<link rel="alternate" hreflang="x-default" href="{BASE}/{alt["en"]}">\n'
    langs = " ".join(f'<a href="{root}{alt[l]}" hreflang="{HTMLLANG[l]}"{" aria-current=page" if l==lang else ""}>{LANGNAME[l]}</a>' for l in LANGS) if alt else ""
    lg = LEGAL[lang]
    nav = (f'<a href="{root}{lang}/index.html">{e(u["home"])}</a><a href="{root}{lang}/nutrients/index.html">{e(u["nutrients"])}</a>'
           f'<a href="{root}{lang}/foods/index.html">{e(FUI[lang]["foods"])}</a><a href="{root}{lang}/pairings/index.html">{e(u["pairings"])}</a><a href="{root}{lang}/hazards.html">{e(u["hazards"])}</a><a href="{root}{lang}/faq.html">{e(FUI[lang]["faq"])}</a>')
    return f"""<!doctype html>
<html lang="{HTMLLANG[lang]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)[:300]}">
<link rel="canonical" href="{BASE}/{path}">
{hl}<meta name="referrer" content="no-referrer"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)[:300]}"><meta property="og:type" content="website">
<style>{CSS}</style></head><body>
<header><a class="brand" href="{root}{lang}/index.html">NutritionKeys</a><nav>{nav}</nav></header>
<main>{body}
<p class="disc">{e(u["disc"])}</p></main>
<footer><div class="langs">{langs}</div><p><a href="{root}privacy/{lg}.html">{e(u["privacy"])}</a> · <a href="{root}terms/{lg}.html">{e(u["terms"])}</a></p></footer>
</body></html>
"""

def main():
    src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "."
    C = lambda n: json.load(open(f"{src}/content/{n}.json", encoding="utf-8"))
    nutrients, inter, hazards, sources, comp, meta = C("nutrients"), C("interactions"), C("hazards"), {s["id"]: s for s in C("sources")}, C("composition"), C("meta")
    foods = {}
    for fn in os.listdir(f"{src}/content/foods"):
        f = json.load(open(f"{src}/content/foods/{fn}", encoding="utf-8")); foods[f["id"]] = f
    reviewed = meta.get("lastReviewed", "")
    for lang in LANGS: shutil.rmtree(f"{out}/{lang}", ignore_errors=True)
    urls = []
    def write(path, content):
        os.makedirs(os.path.dirname(f"{out}/{path}") or out, exist_ok=True)
        open(f"{out}/{path}", "w", encoding="utf-8").write(content); urls.append(path)
    def alt(rel): return {l: f"{l}/{rel}" for l in LANGS}
    def fname(fid, lang): return L(foods[fid]["names"], lang) if fid in foods else fid
    def src_li(sid):
        s = sources.get(sid)
        if not s: return ""
        link = f' <a href="https://doi.org/{e(s["doi"])}" rel="noopener noreferrer">doi:{e(s["doi"])}</a>' if s.get("doi") else (f' <a href="https://pubmed.ncbi.nlm.nih.gov/{e(s["pmid"])}/" rel="noopener noreferrer">PubMed {e(s["pmid"])}</a>' if s.get("pmid") else "")
        return f'<li>{e(s["citation"])}{link}</li>'

    # which nutrients have data
    top = {}
    for fid, c in comp["foods"].items():
        for k, v in c["per100g"].items():
            if isinstance(v, (int, float)) and v > 0 and fid in foods: top.setdefault(k, []).append((v, fid, c.get("state", "")))
    state_lbl = {"raw": {"en": "raw", "fr": "cru", "it": "crudo", "es": "crudo", "de": "roh", "pt": "cru", "pl": "surowe"},
                 "dry": {"en": "dry", "fr": "sec", "it": "secco", "es": "seco", "de": "trocken", "pt": "seco", "pl": "suche"},
                 "cooked": {"en": "cooked", "fr": "cuit", "it": "cotto", "es": "cocinado", "de": "gekocht", "pt": "cozido", "pl": "gotowane"},
                 "brewed": {"en": "brewed", "fr": "infusé", "it": "infuso", "es": "infusionado", "de": "aufgebrüht", "pt": "preparado", "pl": "parzone"}}

    allergen_raw = C("allergens"); allergen_food = allergen_raw["foods"]; allergen_names = {a["key"]: a["names"] for a in allergen_raw["allergens"]}
    def pslug(i): return i["id"].replace("+", "-").replace("_", "-")
    def score(f):
        return (2 if f.get("about") else 0) + len(f.get("properties", [])) + 2 * len(f.get("rules", [])) + len(f.get("warnings", [])) + (3 if f["id"] in comp["foods"] else -100)
    sel = []
    for fid in POPULAR:
        if fid in foods and fid not in sel: sel.append(fid)
    sel = sel[:FOOD_COUNT]
    for f in sorted(foods.values(), key=lambda f: (-score(f), f["id"])):
        if len(sel) >= FOOD_COUNT: break
        if f["id"] not in sel and score(f) > 0: sel.append(f["id"])
    for lang in LANGS:
        u = UI[lang]
        # home
        feats = "".join(f"<li>{e(u[k])}</li>" for k in ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"])
        cta = f'<a class="btn" href="{PLAY_URL}" rel="noopener">{e(u["play_btn"])}</a>' if PLAY_LIVE else f'<span class="soon">{e(u["play_soon"])}</span>'
        rows = {"en": "iron, vitamin C, lycopene…"}
        pick = ["vitamin_c", "iron", "calcium", "carotenoids", "lycopene", "glucosinolates", "curcumin", "omega_3"]
        chips = "".join(f'<li><a href="nutrients/{k}.html">{e(L(next(n for n in nutrients if n["key"]==k)["names"], lang))}</a></li>' for k in pick if any(n["key"] == k for n in nutrients))
        body = f"""<h1>{e(u["app"])}</h1><p><strong>{e(u["tag"])}</strong></p><p>{e(u["home_intro"])}</p><p>{cta}</p>
<h2>{e(u["h_what"])}</h2><ul class="l">{feats}</ul>
<h2>{e(u["nutrients"])}</h2><ul class="grid">{chips}<li><a href="nutrients/index.html">{e(u["nutrients"])} →</a></li></ul>
<h2>{e(FUI[lang]["foods"])}</h2><p>{e(FUI[lang]["foods_intro"])} <a href="foods/index.html">→</a></p>
<h2>{e(u["pairings"])}</h2><p>{e(u["p_intro"])} <a href="pairings/index.html">→</a></p>
<p><a href="faq.html">{e(FUI[lang]["faq"])} →</a></p>
<h2>{e(u["h_free"])}</h2><p>{e(u["free_txt"])}</p>
<h2>{e(u["h_priv"])}</h2><p>{e(u["priv_txt"])}</p>
<h2>{e(u["h_lang"])}</h2><p>{" · ".join(LANGNAME[l] for l in LANGS)}</p>
<p class="tag">{e(u["reviewed"])} {e(reviewed)}. {e(u["upd"])}</p>"""
        write(f"{lang}/index.html", page(lang, f"{lang}/index.html", f'{u["app"]}: {u["tag"][:70]}', u["tag"] + " " + u["home_intro"], body, alt("index.html")))

        # nutrients
        shown = [n for n in nutrients if n.get("roles") or n["key"] in top]
        shown.sort(key=lambda n: L(n["names"], lang).lower())
        items = "".join(f'<li><a href="{n["key"]}.html">{e(L(n["names"], lang))}</a></li>' for n in shown)
        write(f"{lang}/nutrients/index.html", page(lang, f"{lang}/nutrients/index.html", f'{u["nutrients"]} – NutritionKeys', u["n_intro"],
              f'<h1>{e(u["nutrients"])}</h1><p>{e(u["n_intro"])}</p><ul class="grid">{items}</ul>', alt("nutrients/index.html")))
        for n in shown:
            nm = L(n["names"], lang); k = n["key"]
            parts = [f"<h1>{e(nm)}</h1><p>{e(L(n.get('description', {}), lang))}</p>"]
            cr = n.get("claimRule")
            if cr and cr.get("kind") == "PERCENT_NRV":
                parts.append(f'<h2>{e(u["n_claim"])}</h2><p>{e(u["n_src"].format(s=cr["source"], h=cr["high"]))}'
                             + (f' {e(u["n_nrv"].format(v=fmt(n["nrv"]), u=n.get("unit","")))}' if n.get("nrv") else "") + "</p>")
            if n.get("roles"):
                parts.append(f'<h2>{e(u["n_roles"])}</h2>')
                for r in n["roles"]:
                    cond = f'<p class="tag">{e(u["n_cond"])}: {e(L(r["condition"], lang))}</p>' if r.get("condition") else ""
                    parts.append(f'<div class="card"><strong>{e(L(r["title"], lang))}</strong><p>{e(L(r["text"], lang))}</p>{cond}</div>')
                parts.append(f'<p class="tag">{e(u["n_roles_note"])}</p>')
            if k in top and n.get("unit"):
                tl = sorted(top[k], reverse=True)[:12]
                trs = "".join(f'<tr><td>{e(fname(fid, lang))} <span class="tag">({e(L(state_lbl.get(st, {}), lang) or st)})</span></td><td class="n">{fmt(v)} {e(n["unit"])}</td></tr>' for v, fid, st in tl)
                parts.append(f'<h2>{e(u["n_top"].format(n=nm))}</h2><table>{trs}</table><p class="tag">{e(u["n_data"])}</p>')
            desc = L(n.get("description", {}), lang)[:240]
            write(f"{lang}/nutrients/{k}.html", page(lang, f"{lang}/nutrients/{k}.html", f"{nm} – NutritionKeys", desc, "".join(parts), alt(f"nutrients/{k}.html")))

        # pairings
        pl = "".join(f'<li><a href="{pslug(i)}.html">{e(L(i["title"], lang))}</a><br><span class="tag">{e(fname(i["foods"][0], lang))} + {e(fname(i["foods"][1], lang))}</span></li>' for i in inter)
        write(f"{lang}/pairings/index.html", page(lang, f"{lang}/pairings/index.html", f'{u["pairings"]} – NutritionKeys', u["p_intro"],
              f'<h1>{e(u["pairings"])}</h1><p>{e(u["p_intro"])}</p><ul class="grid" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">{pl}</ul>', alt("pairings/index.html")))
        for i in inter:
            s = pslug(i); t = L(i["title"], lang)
            how = f'<h2>{e(u["p_how"])}</h2><p>{e(L(i["howTo"], lang))}</p>' if i.get("howTo") else ""
            study = f'<p class="tag">{e(L(i["study"], lang))}</p>' if isinstance(i.get("study"), dict) else ""
            srcs = "".join(src_li(x) for x in i.get("sources", []))
            body = (f'<h1>{e(t)}</h1><p><span class="ev">{e(u["e_" + i["effect"]])}</span> <span class="ev">{e(u["p_ev"])}: {e(u["ev_" + i["evidence"]])}</span></p>'
                    f'<p><strong>{e(fname(i["foods"][0], lang))} + {e(fname(i["foods"][1], lang))}</strong></p><p>{e(L(i["text"], lang))}</p>{study}{how}'
                    f'<h2>{e(u["p_sources"])}</h2><ul class="l">{srcs}</ul>')
            write(f"{lang}/pairings/{s}.html", page(lang, f"{lang}/pairings/{s}.html", f"{t} – NutritionKeys", L(i["text"], lang)[:240], body, alt(f"pairings/{s}.html")))

        # hazards
        hs = ""
        for h in hazards:
            fl = ", ".join(e(fname(f, lang)) for f in h.get("foods", []))
            hs += f'<div class="card"><strong>{e(L(h["names"], lang))}</strong><p>{e(L(h["text"], lang))}</p><p class="tag">{e(u["h_in"])} {fl}</p><ul class="l">{"".join(src_li(x) for x in h.get("sources", []))}</ul></div>'
        write(f"{lang}/hazards.html", page(lang, f"{lang}/hazards.html", f'{u["hazards"]} – NutritionKeys', u["h_intro"], f'<h1>{e(u["hazards"])}</h1><p>{e(u["h_intro"])}</p>{hs}', alt("hazards.html")))

        # foods (top FOOD_COUNT by amount of sourced content) and FAQ
        for fid in sel:
            f = foods[fid]; nm = L(f["names"], lang); F = FUI[lang]
            parts = [f"<h1>{e(nm)}</h1>"]
            if f.get("scientificName"): parts.append(f'<p class="tag">{e(F["sci"])}: <em>{e(f["scientificName"])}</em></p>')
            if isinstance(f.get("about"), dict): parts.append(f'<p>{e(L(f["about"], lang))}</p>')
            if isinstance(f.get("description"), dict): parts.append(f'<p>{e(L(f["description"], lang))}</p>')
            used = []
            def block(title, items, kind):
                if not items: return
                parts.append(f"<h2>{e(title)}</h2>")
                for it in items:
                    ttl = L(it["title"], lang) if isinstance(it.get("title"), dict) else ""
                    ev = f' <span class="ev">{e(u["e_" + it["effect"]])}</span>' if it.get("effect") in ("UNLOCKS", "REDUCES", "DESTROYS") else ""
                    evl = f' <span class="ev">{e(F["ev"])}: {e(u["ev_" + it["evidence"]].split(":")[0])}</span>' if it.get("evidence") in ("strong", "moderate", "preliminary") else ""
                    study = f'<p class="tag">{e(L(it["study"], lang))}</p>' if isinstance(it.get("study"), dict) else ""
                    used.extend(it.get("sources", []) or [])
                    parts.append(f'<div class="card">{"<strong>"+e(ttl)+"</strong>" if ttl else ""}{ev}{evl}<p>{e(L(it["text"], lang))}</p>{study}</div>')
            block(F["props"], f.get("properties", []), "p")
            block(F["prep"], f.get("rules", []), "r")
            block(F["safety"], f.get("warnings", []), "w")
            hz = [h for h in hazards if fid in h.get("foods", [])]
            if hz: parts.append(f'<p><a href="../hazards.html">{e(F["haz"])}</a>: ' + ", ".join(e(L(h["names"], lang)) for h in hz) + "</p>")
            al = allergen_food.get(fid, {})
            if al:
                lis = "".join(f'<li>{e(F["contains"])}: {e(L(allergen_names[k], lang))}</li>' for k in al.get("contains", []) if k in allergen_names)
                lis += "".join(f'<li>{e(F["varies"])}: {e(L(allergen_names[k], lang))}</li>' for k in al.get("varies", []) if k in allergen_names)
                if lis: parts.append(f'<h2>{e(F["allerg"])}</h2><ul class="l">{lis}</ul>')
            c = comp["foods"].get(fid)
            if c:
                nmap = {n["key"]: n for n in nutrients}
                trs = "".join(f'<tr><td>{e(L(nmap[k]["names"], lang))}</td><td class="n">{fmt(c["per100g"][k])} {e(nmap[k].get("unit",""))}</td></tr>' for k in FOOD_NUTR if k in c["per100g"] and k in nmap)
                st = L(state_lbl.get(c.get("state", ""), {}), lang) or c.get("state", "")
                ssrc = sources.get(c["source"], {}).get("citation", "")
                parts.append(f'<h2>{e(F["nutr"])}</h2><table>{trs}</table><p class="tag">{e(F["state"])}: {e(st)}. {e(F["value_src"])}: {e(ssrc)} ({e(c.get("tableEntry",""))})</p>')
            pr = [i for i in inter if fid in i["foods"]]
            if pr: parts.append(f'<h2>{e(F["pair"])}</h2><ul class="l">' + "".join(f'<li><a href="../pairings/{pslug(i)}.html">{e(L(i["title"], lang))}</a></li>' for i in pr) + "</ul>")
            srcs = "".join(src_li(x) for x in dict.fromkeys(used))
            if srcs: parts.append(f'<h2>{e(F["sources"])}</h2><ul class="l">{srcs}</ul>')
            parts.append(f'<p class="tag">{e(F["more"])}: NutritionKeys</p>')
            desc = (L(f.get("about", {}), lang) or L(f.get("description", {}), lang))[:240]
            write(f"{lang}/foods/{fid}.html", page(lang, f"{lang}/foods/{fid}.html", f"{nm} – NutritionKeys", desc, "".join(parts), alt(f"foods/{fid}.html")))
        F = FUI[lang]
        fl = "".join(f'<li><a href="{fid}.html">{e(L(foods[fid]["names"], lang))}</a></li>' for fid in sorted(sel, key=lambda x: L(foods[x]["names"], lang).lower()))
        write(f"{lang}/foods/index.html", page(lang, f"{lang}/foods/index.html", f'{F["foods"]} – NutritionKeys', F["foods_intro"], f'<h1>{e(F["foods"])}</h1><p>{e(F["foods_intro"])}</p><ul class="grid">{fl}</ul>', alt("foods/index.html")))
        qa = FAQ[lang]
        faqhtml = "".join(f'<div class="card"><h2 style="margin-top:0">{e(q)}</h2><p>{e(a)}</p></div>' for q, a in qa)
        ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}, ensure_ascii=False).replace("</", "<\\/")
        write(f"{lang}/faq.html", page(lang, f"{lang}/faq.html", f'{F["faq"]} – NutritionKeys', qa[0][1], f'<h1>{e(F["faq"])}</h1>{faqhtml}<script type="application/ld+json">{ld}</script>', alt("faq.html")))


    # root: language chooser
    chips = "".join(f'<li><a href="{l}/index.html" hreflang="{HTMLLANG[l]}">{LANGNAME[l]}</a></li>' for l in LANGS)
    hl = "".join(f'<link rel="alternate" hreflang="{HTMLLANG[l]}" href="{BASE}/{l}/index.html">\n' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{BASE}/en/index.html">\n'
    u = UI["en"]
    root = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NutritionKeys: Nutrient Guide</title>
<meta name="description" content="{e(u['tag'])}"><link rel="canonical" href="{BASE}/">{hl}<style>{CSS}</style></head><body>
<header><span class="brand">NutritionKeys</span></header><main><h1>NutritionKeys</h1><p><strong>{e(u['tag'])}</strong></p><p>{e(u['home_intro'])}</p>
<ul class="grid">{chips}</ul>
<p><a href="privacy/en.html">Privacy policy</a> · <a href="terms/en.html">Terms of use</a> — <a href="privacy/fr.html">FR</a> · <a href="privacy/it.html">IT</a></p>
<p class="disc">{e(u['disc'])}</p></main></body></html>"""
    open(f"{out}/index.html", "w", encoding="utf-8").write(root)
    urls = ["index.html"] + urls + [f"privacy/{l}.html" for l in ("en", "fr", "it")] + [f"terms/{l}.html" for l in ("en", "fr", "it")]
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}/{'' if p=='index.html' else p}</loc><lastmod>{today}</lastmod></url>\n" for p in urls) + "</urlset>\n"
    open(f"{out}/sitemap.xml", "w", encoding="utf-8").write(sm)
    open(f"{out}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    open(f"{out}/.nojekyll", "w").write("")
    print(len(urls), "pages")

if __name__ == "__main__": main()
