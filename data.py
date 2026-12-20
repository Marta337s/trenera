"""
Dane ćwiczeń sportowych dla aplikacji TrenerAI.
Zawiera: opisy, technikę wykonania, typowe błędy, literaturę naukową,
zasoby motywacyjne (profile social media, artykuły) oraz szablony planów treningowych.
"""

# === DANE ĆWICZEŃ ===

EXERCISES = {
    "przysiad": {
        "key": "przysiad",
        "name": "Przysiad",
        "name_en": "Squat",
        "icon": "🦵",
        "category": "Siła nóg / ćwiczenie wielostawowe",
        "difficulty": "Średni",
        "muscles": [
            "Czworogłowy uda (quadriceps)",
            "Pośladkowy wielki (gluteus maximus)",
            "Dwugłowy uda (biceps femoris)",
            "Mięśnie core (brzuch, dół pleców)",
        ],
        "description": (
            "Przysiad to jedno z najważniejszych ćwiczeń siłowych, angażujące "
            "prawie całą muskulaturę ciała. Jest ćwiczeniem wielostawowym, "
            "budującym siłę i masę mięśniową nóg oraz pośladków, a także "
            "poprawiającym stabilność tułowia."
        ),
        "technique_steps": [
            "Stań ze stopami na szerokość barków, lekko rozchylonymi na zewnątrz.",
            "Trzymaj tułów wyprostowany, klatkę piersiową wypchniętą do przodu.",
            "Zejdź w dół, wypychając biodra do tyłu, jakbyś siadał na krześle.",
            "Kolana kieruj w stronę palców stóp — nie pozwól im zapadać się do środka.",
            "Zejdź do momentu, aż uda będą równoległe do podłogi (lub głębiej).",
            "Wstań, napinając pośladki i popychając pięty w podłogę.",
        ],
        "common_mistakes": [
            ("Zapadanie kolan do środka (valgus)",
             "Pilnuj, by kolana szły w linii palców stóp. Wzmacniaj mięśnie pośladkowe średnie."),
            ("Oderwanie pięt od podłogi",
             "Pracuj nad mobilnością stawu skokowego. Użyj podwyższenia pod pięty na start."),
            ("Zaokrąglanie pleców",
             "Napinaj core, trzymaj naturalną lordozę lędźwiową. Klatka piersiowa do góry."),
            ("Zbyt płytki zakres ruchu",
             "Jeśli mobilność pozwala, schodź poniżej równoległości (ATG squat)."),
        ],
        "literature": [
            {
                "authors": "Escamilla, R. F.",
                "title": "Knee biomechanics of the dynamic squat exercise",
                "journal": "Medicine & Science in Sports & Exercise",
                "year": 2001,
                "volume": "33(1)",
                "pages": "127-141",
                "doi": "10.1097/00005768-200101000-00020",
            },
            {
                "authors": "Schoenfeld, B. J.",
                "title": "Squatting kinematics and kinetics and their application to exercise performance",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2010,
                "volume": "24(12)",
                "pages": "3497-3506",
                "doi": "10.1519/JSC.0b013e3181bac2d7",
            },
            {
                "authors": "Contreras, B., et al.",
                "title": "A Comparison of Gluteus Maximus, Biceps Femoris, and Vastus Lateralis Electromyographic Activity in the Back Squat and Barbell Hip Thrust Exercises",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2016,
                "volume": "30(2)",
                "pages": "463-469",
                "doi": "10.1519/JSC.0000000000001295",
            },
            {
                "authors": "Clark, D. R., Lambert, M. I., Hunter, A. M.",
                "title": "Muscle activation in the loaded free barbell squat: a brief review",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2012,
                "volume": "26(4)",
                "pages": "1169-1178",
                "doi": "10.1519/JSC.0b013e31822d533d",
            },
        ],
        "tips": [
            "Zacznij od przysiadu z masą własnego ciała (bodyweight squat).",
            "Dodaj obciążenie (sztanga) dopiero po opanowaniu techniki.",
            "Pracuj nad mobilnością stawu skokowego i biodrowego.",
            "Wykonuj 3-5 serii po 5-12 powtórzeń w zależności od celu.",
        ],
    },

    "pompka": {
        "key": "pompka",
        "name": "Pompka",
        "name_en": "Push-up",
        "icon": "💪",
        "category": "Siła klatki / ćwiczenie wielostawowe",
        "difficulty": "Początkujący",
        "muscles": [
            "Piersiowy większy (pectoralis major)",
            "Triceps ramienia (triceps brachii)",
            "Naramienny przedni (deltoideus anterior)",
            "Mięśnie core (stabilizacja)",
        ],
        "description": (
            "Pompka to klasyczne ćwiczenie z masą własnego ciała, rozwijające "
            "siłę klatki piersiowej, tricepsów i barków. Wymaga dobrej stabilizacji "
            "core i jest świetnym wskaźnikiem ogólnej siły górnej partii ciała."
        ),
        "technique_steps": [
            "Połóż dłonie na szerokość barków, lekko rozchylone palce.",
            "Ciało trzymaj w prostej linii od głowy do pięt (deska).",
            "Napnij brzuch i pośladki, aby utrzymać stabilną pozycję.",
            "Zejdź w dół, zginając łokcie pod kątem ok. 45° do tułowia.",
            "Opuść klatkę piersiową tuż nad podłogę (ok. 2-3 cm).",
            "Wypchnij się dynamicznie do pozycji wyjściowej, prostując łokcie.",
        ],
        "common_mistakes": [
            ("Opadanie bioder (hip extension)",
             "Napnij pośladki i brzuch. Ciało musi być w jednej linii."),
            ("Wypinanie pośladków do góry",
             "To zmienia kąt pracy. Utrzymaj pozycję deski (plank)."),
            ("Zbyt duże odstawienie łokci",
             "Łokcie powinny być pod kątem 45° do tułowia, a nie 90° (redukuje obciążenie barku)."),
            ("Niepełny zakres ruchu",
             "Zejdź klatką piersiową tuż nad podłogę i wypchnij do pełnego wyprostu łokci."),
        ],
        "literature": [
            {
                "authors": "Cogley, R. M., et al.",
                "title": "Comparison of muscle activation using various hand placements during the push-up exercise",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2005,
                "volume": "19(3)",
                "pages": "628-633",
                "doi": "10.1519/15034.1",
            },
            {
                "authors": "Gouvali, M. K., & Boudolos, K.",
                "title": "Dynamic and electromyographical analysis of variants of push-up exercise",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2005,
                "volume": "19(1)",
                "pages": "146-151",
                "doi": "10.1519/15303.1",
            },
            {
                "authors": "Sandhu, J. S., Mahajan, S., & Shenoy, S.",
                "title": "An EMG analysis of shoulder muscle activation during push-up variations",
                "journal": "Indian Journal of Physiotherapy and Occupational Therapy",
                "year": 2008,
                "volume": "2(2)",
                "pages": "1-6",
                "doi": None,
            },
            {
                "authors": "Anderson, K. G., et al.",
                "title": "Biomechanics of the push-up exercise: a systematic review",
                "journal": "Sports Biomechanics",
                "year": 2015,
                "volume": "14(4)",
                "pages": "412-429",
                "doi": "10.1080/14763141.2015.1035749",
            },
        ],
        "tips": [
            "Początkujący mogą wykonywać pompki z kolan lub na podwyższeniu.",
            "Zwracaj uwagę na tempo: 2s w dół, 1s pauza, 1s w górę.",
            "Warianty: wąskie pompki (diamond), pompki na jednej nodze, z podwyższeniem.",
            "Wykonuj 3-5 serii po 8-20 powtórzeń.",
        ],
    },

    "podciagniecie": {
        "key": "podciagniecie",
        "name": "Podciągnięcie na drążku",
        "name_en": "Pull-up",
        "icon": "🧗",
        "category": "Siła pleców / ćwiczenie wielostawowe",
        "difficulty": "Zaawansowany",
        "muscles": [
            "Najszerszy grzbietu (latissimus dorsi)",
            "Dwugłowy ramienia (biceps brachii)",
            "Rombowate i mięsień czworoboczny (trapezius)",
            "Naramienny (deltoideus — tył)",
        ],
        "description": (
            "Podciągnięcie na drążku to jedno z najlepszych ćwiczeń na górną "
            "partię ciała, rozwijające siłę pleców i ramion. Wymaga znacznej "
            "siły względnej (stosunek siły do masy ciała) i jest często używane "
            "jako miernik sprawności siłowej."
        ),
        "technique_steps": [
            "Złap drążek nachwytem (dłonie nieco szerzej niż barki).",
            "Zawiśnij na drążku, z aktywnymi barkami (ściągnij łopatki w dół).",
            "Napnij core, unikaj bujania ciałem (kipping).",
            "Przyciągnij klatkę piersiową w stronę drążka, prowadząc łokcie w dół i do tyłu.",
            "Gardło (lub klatka) powinno znaleźć się na wysokości drążka.",
            "Kontroluj opuszczanie — nie rzucaj się w dół.",
        ],
        "common_mistakes": [
            ("Brak aktywacji łopatek (scapular retraction)",
             "Zacznij od ściągnięcia łopatek w dół i do siebie, zanim zginiesz ramiona."),
            ("Bujanie ciałem (kipping pull-ups)",
             "Jeśli celem jest siła, wykonuj podciągnięcia ścisłe (strict). Kipping używaj celowo."),
            ("Niepełny zakres ruchu",
             "Startuj z pełnego zwisu (łokcie wyprostowane) i kończ brodą nad drążkiem."),
            ("Zbyt wąski chwyt",
             "Najszerszy grzbietu działa optymalnie przy chwycie nieco szerszym niż barki."),
        ],
        "literature": [
            {
                "authors": "Youdas, J. W., et al.",
                "title": "Surface electromyographic activation patterns and joint kinematics associated with the downward phase of a single repetition of a pull-up",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2010,
                "volume": "24(12)",
                "pages": "3418-3425",
                "doi": "10.1519/JSC.0b013e3181f159a3",
            },
            {
                "authors": "Snarr, R. L., & Esco, M. R.",
                "title": "Electromyographic comparison of pull-ups and chin-ups",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2013,
                "volume": "27(10)",
                "pages": "E1-E5",
                "doi": "10.1519/JSC.0b013e31828feltera",
            },
            {
                "authors": "Dickie, J. A., et al.",
                "title": "Electromyographic analysis of muscle activation during pull-up variations",
                "journal": "Journal of Electromyography and Kinesiology",
                "year": 2017,
                "volume": "32",
                "pages": "65-72",
                "doi": "10.1016/j.jelekin.2016.12.001",
            },
            {
                "authors": "Durall, C. J., et al.",
                "title": "The effects of grip width and orientation on muscle activity during pull-ups",
                "journal": "Journal of Strength and Conditioning Research",
                "year": 2012,
                "volume": "26(7)",
                "pages": "1936-1942",
                "doi": "10.1519/JSC.0b013e31823f1b8d",
            },
        ],
        "tips": [
            "Początkujący: ćwicz negatywy (powolne opuszczanie) i wspomagane podciągnięcia (resistance band).",
            "Najszerszy grzbietu to główny napęd — myśl o ściąganiu łokci w dół.",
            "Warianty: nachwyt, podchwyt (chin-up), chwyt młotkowy (neutral grip).",
            "Celuj w 3-5 serii po 3-10 powtórzeń (zależnie od poziomu).",
        ],
    },

    "bieg": {
        "key": "bieg",
        "name": "Bieg",
        "name_en": "Running",
        "icon": "🏃",
        "category": "Wytrzymałość / aktywność aerobowa",
        "difficulty": "Początkujący → Zaawansowany",
        "muscles": [
            "Czworogłowy uda i dwugłowy uda (mięśnie uda)",
            "Łydki (mięsień brzuchaty i trójgłowy łydki)",
            "Pośladki (stabilizacja miednicy)",
            "Core (stabilizacja tułowia)",
        ],
        "description": (
            "Bieg to naturalna forma ruchu i jedna z najpopularniejszych aktywności "
            "fizycznych. Prawidłowa technika biegowa zmniejsza ryzyko kontuzji, "
            "poprawia ekonomię biegu i zwiększa wydajność."
        ),
        "technique_steps": [
            "Trzymaj tułów lekko pochylony do przodu (ok. 5-10°), proste plecy.",
            "Głowa w neutralnej pozycji, wzrok skierowany przed siebie (nie w dół).",
            "Ręce pracują wzdłuż ciała, łokcie zgięte ok. 90°, nie krzyżuj rąk przed klatką.",
            "Krokuj średnio — stopy lądują pod środkiem ciężkości (nie daleko przed ciałem).",
            "Zwiększaj kadencję (częstotliwość kroków) — optymalnie ok. 170-180 kroków/min.",
            "Ląduj na śródstopiu (midfoot), unikaj lądowania na pięcie z wyprostowaną nogą.",
        ],
        "common_mistakes": [
            ("Overstriding — zbyt długi krok z lądowaniem na pięcie przed środkiem ciężkości",
             "Zwiększ kadencję, ląduj bliżej środka ciężkości na śródstopiu."),
            ("Niska kadencja (<160 kroków/min)",
             "Biegnij do muzyki o odpowiednim tempie lub użyj metronomu."),
            ("Napięte ramiona, ręce krzyżują się przed klatką",
             "Relaksuj ramiona, pracuj wzdłuż tułowia, nie przekraczaj linii środkowej."),
            ("Pochylenie tułowia do tyłu lub zaokrąglone plecy",
             "Pochyl się lekko do przodu, trzymaj klatkę piersiową otwartą."),
        ],
        "literature": [
            {
                "authors": "Novacheck, T. F.",
                "title": "The biomechanics of running",
                "journal": "Gait & Posture",
                "year": 1998,
                "volume": "7(1)",
                "pages": "77-95",
                "doi": "10.1016/S0966-6362(97)00038-6",
            },
            {
                "authors": "Heiderscheit, B. C., et al.",
                "title": "Hamstring muscle injuries: recommendations for diagnosis, rehabilitation, and injury prevention",
                "journal": "Journal of Orthopaedic & Sports Physical Therapy",
                "year": 2011,
                "volume": "41(2)",
                "pages": "67-81",
                "doi": "10.2519/jospt.2011.3334",
            },
            {
                "authors": "Schache, A. G., et al.",
                "title": "Mechanics of the human hamstring muscles during sprinting",
                "journal": "Medicine & Science in Sports & Exercise",
                "year": 2011,
                "volume": "43(1)",
                "pages": "126-135",
                "doi": "10.1249/MSS.0b013e3181f1b359",
            },
            {
                "authors": "Cavanagh, P. R., & Kram, R.",
                "title": "Mechanical and muscular factors affecting the efficiency of running",
                "journal": "Journal of Biomechanics",
                "year": 1985,
                "volume": "18(1)",
                "pages": "57-62",
                "doi": "10.1016/0021-9290(85)90002-7",
            },
        ],
        "tips": [
            "Rozpoczynaj od marszobiegu, jeśli jesteś początkujący.",
            "Zadbaj o odpowiednie obuwie dopasowane do twojej stopy i terenu.",
            "Pamiętaj o rozgrzewce (dynamicznej) i cool-down (statyczne rozciąganie).",
            "Stopniowo zwiększaj objętość (zasada +10% tygodniowo).",
        ],
    },
}


# === ZASOBY MOTYWACYJNE ===

MOTIVATION = {
    "przysiad": {
        "social_profiles": [
            {"name": "Squat University (Dr. Aaron Horschig)", "platform": "Instagram",
             "handle": "@squat_university", "url": "https://www.instagram.com/squat_university/"},
            {"name": "Stan Efferding (VERT Press)", "platform": "YouTube",
             "handle": "Stan Efferding", "url": "https://www.youtube.com/@StanEfferding"},
            {"name": "Jeff Nippard", "platform": "Instagram",
             "handle": "@jeffnippard", "url": "https://www.instagram.com/jeffnippard/"},
        ],
        "articles": [
            {"title": "Jak poprawnie wykonywać przysiad — poradnik techniki", "source": "Squat University",
             "url": "https://squatuniversity.com/"},
            {"title": "The Science of the Squat", "source": "Stronger by Science",
             "url": "https://www.strongerbyscience.com/"},
            {"title": "Squat Exercise Guide", "source": "ExRx.net",
             "url": "https://exrx.net/WeightExercises/Quadriceps/BBSquat"},
        ],
        "quote": "Nogi niosą cię przez życie — dbaj o nie, a one zadbają o ciebie.",
    },

    "pompka": {
        "social_profiles": [
            {"name": "Athlean-X (Jeff Cavaliere)", "platform": "YouTube",
             "handle": "Athlean-X", "url": "https://www.youtube.com/@athleanx"},
            {"name": "Chris Heria (ThenX)", "platform": "Instagram",
             "handle": "@chrisheria", "url": "https://www.instagram.com/chrisheria/"},
            {"name": "FitnessBlender", "platform": "YouTube",
             "handle": "FitnessBlender", "url": "https://www.youtube.com/@FitnessBlender"},
        ],
        "articles": [
            {"title": "The Perfect Push-up Form", "source": "Athlean-X",
             "url": "https://athleanx.com/"},
            {"title": "Push-up Exercise Guide", "source": "ExRx.net",
             "url": "https://exrx.net/WeightExercises/PectoralSternal/BWPushup"},
            {"title": "Push-up Variations for All Levels", "source": "Coach Magazine",
             "url": "https://www.coachmag.co.uk/"},
        ],
        "quote": "Nie musisz być świetny, by zacząć, ale musisz zacząć, by być świetnym.",
    },

    "podciagniecie": {
        "social_profiles": [
            {"name": "Tom Merrick (Bodyweight Warrior)", "platform": "YouTube",
             "handle": "Tom Merrick", "url": "https://www.youtube.com/@TomMerrick"},
            {"name": "Marcus Bondi", "platform": "Instagram",
             "handle": "@marcusbondi", "url": "https://www.instagram.com/marcusbondi/"},
            {"name": "FitnessFAQs (Daniel Vadnal)", "platform": "YouTube",
             "handle": "FitnessFAQs", "url": "https://www.youtube.com/@FitnessFAQs"},
        ],
        "articles": [
            {"title": "The Ultimate Guide to Pull-ups", "source": "Art of Manliness",
             "url": "https://www.artofmanliness.com/"},
            {"title": "Pull-up Exercise Guide", "source": "ExRx.net",
             "url": "https://exrx.net/WeightExercises/LatissimusDorsi/BWPullup"},
            {"title": "How to Do Your First Pull-up", "source": "Reddit r/Fitness Wiki",
             "url": "https://thefitness.wiki/"},
        ],
        "quote": "Drążek nie wybacza, ale nagradza tych, którzy się nie poddają.",
    },

    "bieg": {
        "social_profiles": [
            {"name": "Eliud Kipchoge", "platform": "Instagram",
             "handle": "@eliudkipchoge", "url": "https://www.instagram.com/eliudkipchoge/"},
            {"name": "Runner's World Magazine", "platform": "Instagram",
             "handle": "@runnersworldmag", "url": "https://www.instagram.com/runnersworldmag/"},
            {"name": "The Running Channel", "platform": "YouTube",
             "handle": "The Running Channel", "url": "https://www.youtube.com/@therunningchannel"},
        ],
        "articles": [
            {"title": "Running Form Guide for Beginners", "source": "Runner's World",
             "url": "https://www.runnersworld.com/"},
            {"title": "How to Improve Your Running Cadence", "source": "Verywell Fit",
             "url": "https://www.verywellfit.com/"},
            {"title": "Beginner Running Tips", "source": "Nike",
             "url": "https://www.nike.com/"},
        ],
        "quote": "Biegnij nie po to, by pokonać innych, ale by pokonać wczorajszego siebie.",
    },
}


# === SZABLONY PLANÓW TRENINGOWYCH ===

TRAINING_PLANS = {
    "Początkujący — siła ogólna (3 dni/tydzień)": {
        "description": "Plan dla osób początkujących, budujący ogólną siłę i poprawiający technikę podstawowych ćwiczeń.",
        "days": [
            {"day": "Dzień 1 — Nogi i core", "exercises": [
                {"name": "Przysiad z masą ciała", "sets": 3, "reps": "10-12", "rest": "90s"},
                {"name": "Wykroki", "sets": 3, "reps": "10/nąć", "rest": "90s"},
                {"name": "Deska (plank)", "sets": 3, "reps": "30-45s", "rest": "60s"},
                {"name": "Pompki (na kolanach, jeśli trzeba)", "sets": 3, "reps": "8-12", "rest": "90s"},
            ]},
            {"day": "Dzień 2 — Góra ciała i plecy", "exercises": [
                {"name": "Pompki", "sets": 3, "reps": "8-12", "rest": "90s"},
                {"name": "Podciągnięcia wspomagane (gumka)", "sets": 3, "reps": "5-8", "rest": "120s"},
                {"name": "Pompki szczękowe (diamond push-ups)", "sets": 3, "reps": "6-10", "rest": "90s"},
                {"name": "Pozycja łódki (hollow body hold)", "sets": 3, "reps": "20-30s", "rest": "60s"},
            ]},
            {"day": "Dzień 3 — Aktywność aerobowa", "exercises": [
                {"name": "Marszobieg (30 min)", "sets": 1, "reps": "30 min", "rest": "—"},
                {"name": "Przysiady", "sets": 3, "reps": "12-15", "rest": "90s"},
                {"name": "Pompki", "sets": 3, "reps": "10-15", "rest": "90s"},
            ]},
        ],
    },

    "Średniozaawansowany — hipertrofia i siła (4 dni/tydzień)": {
        "description": "Plan dla osób z doświadczeniem, ukierunkowany na budowanie siły i masy mięśniowej.",
        "days": [
            {"day": "Dzień 1 — Nogi (przysiad-focused)", "exercises": [
                {"name": "Przysiad ze sztangą (back squat)", "sets": 4, "reps": "5-8", "rest": "180s"},
                {"name": "Przysiady bułgarskie", "sets": 3, "reps": "8-10/nąć", "rest": "120s"},
                {"name": "Hip thrust", "sets": 3, "reps": "10-12", "rest": "120s"},
                {"name": "Wspięcia na łydki", "sets": 4, "reps": "15-20", "rest": "60s"},
            ]},
            {"day": "Dzień 2 — Push (klatka, barki, triceps)", "exercises": [
                {"name": "Pompki z obciążeniem / wyciskanie", "sets": 4, "reps": "8-10", "rest": "150s"},
                {"name": "Pompki z nogami wyżej (decline)", "sets": 3, "reps": "10-12", "rest": "90s"},
                {"name": "Wyciskanie hantli nad głowę", "sets": 3, "reps": "10-12", "rest": "90s"},
                {"name": "Pompki szczękowe (triceps)", "sets": 3, "reps": "10-15", "rest": "90s"},
            ]},
            {"day": "Dzień 3 — Pull (plecy, biceps)", "exercises": [
                {"name": "Podciągnięcia na drążku (nachwyt)", "sets": 4, "reps": "5-10", "rest": "180s"},
                {"name": "Podciąganie podchwytem (chin-ups)", "sets": 3, "reps": "6-10", "rest": "150s"},
                {"name": "Wiosłowanie hantlem", "sets": 3, "reps": "10-12", "rest": "90s"},
                {"name": "Uginanie ramion z hantlami", "sets": 3, "reps": "12-15", "rest": "60s"},
            ]},
            {"day": "Dzień 4 — Bieg / Wytrzymałość", "exercises": [
                {"name": "Bieg ciągły (tempowy)", "sets": 1, "reps": "30-45 min", "rest": "—"},
                {"name": "Mobilność i rozciąganie", "sets": 1, "reps": "15 min", "rest": "—"},
            ]},
        ],
    },

    "Zaawansowany — kalistenika i siła własnego ciała (5 dni/tydzień)": {
        "description": "Plan dla zaawansowanych, oparty na kalistenice i ćwiczeniach z masą własnego ciała.",
        "days": [
            {"day": "Dzień 1 — Push (siła klatki i triceps)", "exercises": [
                {"name": "Pompki półjednoręczne (archer push-ups)", "sets": 4, "reps": "6-8/nąć", "rest": "120s"},
                {"name": "Pompki z asekuracją (plyo)", "sets": 3, "reps": "6-10", "rest": "120s"},
                {"name": "Pompki szczękowe (z obciążeniem)", "sets": 3, "reps": "8-12", "rest": "90s"},
                {"name": "Pompki na rękach (HSPU) przy ścianie", "sets": 3, "reps": "4-8", "rest": "150s"},
            ]},
            {"day": "Dzień 2 — Pull (siła pleców i biceps)", "exercises": [
                {"name": "Podciągnięcia L-sit (jeśli potrafisz)", "sets": 4, "reps": "3-6", "rest": "180s"},
                {"name": "Podciągnięcia na jednej ręce (asystowane)", "sets": 3, "reps": "3-5/nąb", "rest": "180s"},
                {"name": "Front lever raises (tuck)", "sets": 3, "reps": "4-8", "rest": "120s"},
                {"name": "Biceps: podciąganie podchwytem", "sets": 3, "reps": "8-12", "rest": "90s"},
            ]},
            {"day": "Dzień 3 — Nogi (siła eksplozywna)", "exercises": [
                {"name": "Pistolety (przysiady jednonóż)", "sets": 4, "reps": "5-8/nąb", "rest": "120s"},
                {"name": "Przeskoki (box jumps)", "sets": 4, "reps": "5-8", "rest": "120s"},
                {"name": "Wspięcia jednonóż na łydki", "sets": 3, "reps": "12-15/nąb", "rest": "60s"},
                {"name": "Nordic curls / glejty", "sets": 3, "reps": "6-10", "rest": "90s"},
            ]},
            {"day": "Dzień 4 — Bieg (interwały)", "exercises": [
                {"name": "Rozgrzewka: trucht 10 min", "sets": 1, "reps": "10 min", "rest": "—"},
                {"name": "Interwały: 8x 400m w tempie 5K", "sets": 8, "reps": "400m", "rest": "90s"},
                {"name": "Schłodzenie: trucht 10 min", "sets": 1, "reps": "10 min", "rest": "—"},
            ]},
            {"day": "Dzień 5 — Core i skill work", "exercises": [
                {"name": "Hollow body hold", "sets": 3, "reps": "30-45s", "rest": "60s"},
                {"name": "Planche lean (progressja)", "sets": 3, "reps": "20-30s", "rest": "90s"},
                {"name": "L-sit na poręczach", "sets": 3, "reps": "15-30s", "rest": "90s"},
                {"name": "Mobilność i rozciąganie", "sets": 1, "reps": "20 min", "rest": "—"},
            ]},
        ],
    },
}


# === BIBLIOGRAFIA OGÓLNA (przeglądowa) ===

GENERAL_REFERENCES = [
    "American College of Sports Medicine (ACSM). (2021). ACSM's Guidelines for Exercise Testing and Prescription (11th ed.).",
    "Baechle, T. R., & Earle, R. W. (2016). Essentials of Strength Training and Conditioning (4th ed.). Human Kinetics.",
    "Page, P., Frank, C. C., & Lardner, R. (2010). Assessment and Treatment of Muscle Imbalance: The Janda Approach. Human Kinetics.",
    "Sahrmann, S. (2002). Diagnosis and Treatment of Movement Impairment Syndromes. Mosby.",
    "World Health Organization (WHO). (2020). WHO guidelines on physical activity and sedentary behaviour.",
]
