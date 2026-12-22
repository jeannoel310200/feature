# Review du code : Clean Code et principes SOLID

Review de l'état de `main` au commit `9cd5d2c`. Cette PR ne modifie aucun code : elle ne contient que ce document, pour que chaque point puisse être discuté dans les commentaires.

Les bugs de la section 1 ont été **vérifiés en exécutant l'application** (client de test FastAPI avec SQLite). Les autres points viennent de la lecture du code.

Légende : 🔴 bloquant (bug ou faille) · 🟠 à corriger · 🟡 amélioration

---

## 1. Bugs et failles

### 🔴 1.1 `GET /admin/movies` plante (500)
`app/modules/admin/router.py:70` appelle `service.get_all_movie()`, mais cette méthode n'existe pas dans `MovieService`. Seul `MovieRepository.movie_list()` existe (`repository.py:36`).
**Correction :** ajouter `MovieService.list_movies(limit, offset)` qui délègue au repository, et exposer `limit` et `offset` dans la route.

### 🔴 1.2 `POST /admin/add_movie` et `PATCH /admin/update_movie/{id}` plantent (500)
`router.py:22` construit `MovieService(MovieRepository(db), UserRepository(db))`, alors que le constructeur attend un `VideoStorageService` en second argument (`service.py:20-25`). Ensuite, `self.video_service._save_video(...)` est appelé sur un `UserRepository`, qui n'a pas cette méthode.
**Correction :** injecter `VideoStorageService()` dans `_movie_service`. Le `UserRepository` n'est pas utilisé par `MovieService`, il faut donc l'enlever.

### 🔴 1.3 `DELETE /admin/movies/{id}` n'est pas protégé
`router.py:107-116` : cette route n'a pas `Depends(require_admin)`, contrairement aux trois autres routes admin. Elle est donc appelable **sans être connecté**. Si le film existe et que la séance est à plus de 48 h, il est supprimé, vidéo comprise.
**Correction :** protéger toutes les routes du router d'un coup avec `APIRouter(..., dependencies=[Depends(require_admin)])`. On évite ainsi l'oubli et les paramètres `current_admin` inutilisés. Ajouter un test qui vérifie le 401 sans token.

### 🔴 1.4 `MovieNotFound` n'est jamais traité : 500 au lieu de 404
`service.py:16` et `:58` : la méthode s'appelle `_get_movie_or_404` mais lève une exception métier qu'aucun handler n'intercepte dans `main.py`. Le client reçoit un 500.
**Correction :** enregistrer un `exception_handler(MovieNotFound)` qui renvoie 404 (voir aussi 2.1).

### 🔴 1.5 `/auth/docs/login` contourne la limitation de débit
`auth/router.py:37-52` : la route de login pour Swagger est cachée du schéma (`include_in_schema=False`) mais **reste active en production**. Elle n'a pas de `@limiter.limit`, donc on peut tester des mots de passe sans limite. J'ai envoyé 8 tentatives de suite sans aucun 429, alors que `/auth/login` bloque à la 5e.
**Correction :** ne monter cette route que si `environment == "development"`, ou la supprimer et utiliser `/auth/login` avec le bouton Authorize.

### 🔴 1.6 Inscription : si l'email échoue, le compte est créé sans vérification
`register/service.py:64-78` : si l'envoi échoue ou renvoie `None`, le service **crée directement l'utilisateur**, sans vérification d'email. Comme `EmailService.send_email` est un stub qui renvoie toujours `None` (`core/email.py`), tous les comptes sont aujourd'hui créés sans vérification. De plus `is_verified_after_register` est mis à `True` (`:85`) au moment de l'envoi, avant que l'utilisateur ait saisi son code.
**Correction :** fail-closed. Si l'email ne part pas, renvoyer une erreur (503) et ne pas créer le compte. Mettre `is_verified_after_register` à `True` uniquement après validation du code. S'il s'agit d'un contournement voulu pour le développement, le conditionner à `environment == "development"`.

### 🟠 1.7 Le message d'erreur contredit la règle
`service.py:48-52` : la condition `seance2 - seance1 < 3h` exige **au moins** 3 h d'écart, mais le message dit « must not exceed 3 hours ». Le message ou la règle est faux. Préciser aussi ce que l'on veut (minimum, maximum, ou exactement).

### 🟠 1.8 L'URL de la vidéo ne mène nulle part
`video_storage_service.py:47` stocke `BASE_URL + /api/uploads/video/<fichier>`, mais `main.py` ne monte aucune route statique pour servir `uploads/`. Le préfixe `/api` est de plus écrit en dur au lieu d'utiliser `settings.app_prefix`.
**Correction :** stocker la **clé de stockage** en base (`video/<uuid>.mp4`) et calculer l'URL à la lecture (ou générer une URL signée). Cela évite aussi la reconstruction fragile de `service.py:62-65` (`rsplit("/")` puis `uploads/video/...`) et permet de changer de domaine sans migration.

### 🟠 1.9 Upload : tout le fichier est lu en mémoire avant le contrôle de taille
`video_storage_service.py:34-38` : `await video.read()` charge jusqu'à la taille complète du corps, puis compare à 50 Mo. Un client peut envoyer un fichier énorme et saturer la mémoire.
**Correction :** lire par blocs (`while chunk := await video.read(1 << 20)`) et refuser dès que la limite est dépassée, ou limiter la taille côté reverse proxy.

### 🟠 1.10 `updated_at` : `onupdate=func.now` sans parenthèses
`shared/model/base.py:22` passe la fonction `func.now` au lieu de `func.now()`. Je pense que c'est la raison pour laquelle `service.py:123` doit écrire `updated_at` à la main. À corriger dans le modèle, puis supprimer la ligne dans le service.

### 🟠 1.11 Fichiers orphelins en cas d'échec
- `add_movie` : la vidéo est écrite sur le disque avant `repo.create`. Si la base échoue, le fichier reste (`service.py:76-85`).
- `update_movie_content` : la nouvelle vidéo est écrite avant `repo.update`, même problème (`:118-128`).
**Correction :** envelopper dans un `try/except` qui supprime le fichier fraîchement écrit en cas d'échec.

### 🟠 1.12 Docker : le healthcheck ne peut jamais réussir
`docker-compose.yml` : le healthcheck exécute `pg_isready -U developer -d feature`, alors que la base est créée avec `POSTGRES_USER=postgres` et `POSTGRES_DB=mydb`. Le service `api` attend `service_healthy`, il ne démarre donc pas. Utiliser les mêmes variables partout (`-U $${POSTGRES_USER} -d $${POSTGRES_DB}`).

### 🟠 1.13 Docker : image de production non adaptée
- `entrypoint.sh` lance `uvicorn --reload` : à réserver au développement.
- `Dockerfile` : le conteneur tourne en root, `COPY . .` avant `pip install` casse le cache des couches, et le `COPY pyproject.toml` initial ne sert à rien. Il manque aussi un `.dockerignore`.

### 🟡 1.14 Sécurité, points secondaires
- `auth/service.py:56-79` : la rotation du refresh token n'est pas atomique. Lire la session, puis la supprimer, puis en créer une autre permet à deux requêtes simultanées d'utiliser le même token. Utiliser `DELETE ... RETURNING` ou un verrou.
- Les access et refresh tokens sont signés avec la même clé et n'ont pas de claim `type`. Ajouter `"type": "access"` / `"refresh"` et le vérifier au décodage.
- `register/schema.py:10` : `max_length=20` sur le mot de passe est une limite arbitraire et trop basse. Elle limite l'entropie sans raison puisque le mot de passe est haché.
- `auth/service.py:31` : `verify_password` n'est pas appelé quand l'email n'existe pas, ce qui laisse une différence de temps de réponse (énumération des comptes). Appeler un faux hash dans ce cas.
- `limiter` : `main.py` ne définit ni `app.state.limiter` ni le handler `RateLimitExceeded`, et `get_remote_address` renverra l'IP du proxy derrière un reverse proxy. Le 429 fonctionne en test, mais à vérifier en déploiement.

---

## 2. Principes SOLID

### S : Responsabilité unique
- **2.1 `MovieService`** (`admin/service.py`) fait cinq choses : règles métier des séances, règle des 48 h, orchestration du stockage, construction des clés de fichiers, et **traduction en erreurs HTTP**. Un service métier ne devrait pas lever `HTTPException` (`:35, :43, :49`) : cela le lie à FastAPI. Lever des exceptions métier (`InvalidSessionSchedule`, `MovieNotFound`, `MovieLocked`) et les traduire en HTTP dans des handlers, une seule fois dans `main.py`.
  Extraire la planification dans un objet dédié, par exemple `SessionSchedulePolicy.validate(seance1, seance2)`, testable sans base ni HTTP.
- **2.2 `PendingService.register`** (`register/service.py:38-87`) vérifie l'unicité, supprime l'ancienne demande, crée la demande, génère le code, crée le token, envoie l'email, et gère le repli. Le découper : `_ensure_email_available`, `_create_pending`, `_notify`.
- **2.3 Repositories** : chaque méthode fait son propre `commit()`. Il n'y a donc pas de transaction qui couvre plusieurs opérations. Exemple : `register` fait create, puis create user, puis delete pending, en trois commits séparés. Si le deuxième échoue, l'état est incohérent. Faire gérer le `commit` par la couche service (ou un Unit of Work) et laisser les repositories faire seulement `add` / `flush`.
- **2.4 Router** : `_parse_payload_add_movie` et `_parse_payload_update_movie` (`router.py:25-59`) sont deux copies du même code. Une seule fonction générique suffit.

### O : Ouvert/fermé
- **2.5 `seance1_*` / `seance2_*`** (`admin/model.py`) : deux séances codées en dur en colonnes. Une troisième séance impose une migration et une modification de tous les schémas et services. Un modèle `Screening(movie_id, starts_at, is_finished)` en relation un-à-plusieurs serait ouvert à l'extension, et les règles « séance 2 après séance 1 » deviendraient « les séances sont ordonnées ».
- **2.6** La règle des 48 h est répétée à `service.py:98` et `:139`, avec des messages différents. Une seule méthode `_assert_editable(movie, action)`.

### L : Substitution de Liskov
- **2.7 `StorageDriver`** (`core/storage_file.py:10-21`) définit son contrat avec `raise NotImplementedError`. Utiliser `abc.ABC` + `@abstractmethod`, ou un `Protocol`, pour que l'oubli d'une méthode soit détecté à l'instanciation et non à l'exécution.
- **2.8** Le contrat de `delete` n'est pas précisé (silencieux si absent ?) alors que `read_bytes` lève `FileNotFoundError`. Documenter ou uniformiser, pour qu'un futur `S3StorageDriver` soit réellement substituable.

### I : Ségrégation des interfaces
- **2.9** `StorageDriver` impose `read_bytes` et `exists` à tous les consommateurs, alors que `VideoStorageService` n'utilise que `save_bytes` et `delete`. Acceptable pour l'instant ; à scinder (`Writer` / `Reader`) si le driver grossit.
- **2.10** `MovieService` reçoit un `UserRepository` dont il n'a pas besoin (cf. 1.2). C'est une violation directe.

### D : Inversion des dépendances
- **2.11** `MovieService` et `VideoStorageService` appellent `get_storage()` en global (`service.py:12-13`, `video_storage_service.py:20-21`) au lieu de recevoir un `StorageDriver` dans le constructeur. Impossible à tester avec un faux driver sans patcher le module. Injecter le driver par `Depends`.
- **2.12** `PendingService` reçoit la **classe** `EmailService` et non une instance (`register/router.py:19`), et `send_email(code)` n'a pas de `self` (`core/email.py:2`). Cela ne fonctionne que par accident. Définir une interface `EmailSender` (Protocol), l'injecter en instance, et lui passer **le destinataire** en plus du code.
- **2.13** Les services dépendent des classes concrètes de repositories. Des `Protocol` rendraient les tests unitaires possibles sans SQLite.
- **2.14** Appels à `get_settings()` au niveau du module (`security.py:11`, `session.py:6`, `video_storage_service.py:7,11`, etc.). La configuration est figée à l'import, ce qui oblige `conftest.py` à patcher des modules. Passer la configuration par injection (`Depends(get_settings)`).

---

## 3. Clean Code

### Duplication
- `admin/schema.py:16-24` et `:41-49` : le validateur `parse_datetime` est copié-collé. Extraire un type annoté (`LocalDateTime = Annotated[datetime, BeforeValidator(...)]`).
- `AddMovieResponse` et `UpdateMovieResponse` (`:27-34`, `:51-58`) sont identiques ; `MovieRead` en est un sur-ensemble. Garder un seul modèle de réponse.
- `shared/dependencies/auth.py:34-56` : `require_admin` réécrit `require_role` ; la conversion du rôle est faite deux fois. `require_admin = require_role(UserRole.admin)`. De plus `user.role` est déjà un `UserRole` ; le `isinstance` est superflu.
- `auth/service.py:36, 49, 81` : `settings` est récupéré trois fois (et `get_settings` est importé deux fois, lignes 5 et 21). Le prendre une fois dans le constructeur.

### Nommage et lisibilité
- Fautes de frappe : `_ATTEMPS` → `_ATTEMPTS`, `"Runnig migration"` (entrypoint), `Impossible generate code`, migrations nommées `refresession`, classe `UUIDStampz`.
- `cancel_movie` (`router.py:111`) est en réalité un delete ; la route s'appelle `/movies/{id}` alors que les autres sont `/add_movie` et `/update_movie/{id}`. Choisir une convention REST : `POST /admin/movies`, `PATCH /admin/movies/{id}`, `DELETE /admin/movies/{id}`.
- `repo.update(movie, data: dict)` et `repo.create(data: dict)` : des `dict` non typés font perdre toute vérification. Passer des objets typés (le schéma Pydantic ou le modèle).
- Mélange français/anglais dans les messages d'erreur, les logs et les commentaires. Choisir une langue (l'API en anglais, par exemple).
- Mélange `camelCase` (`accessToken`, `refreshToken`) et `snake_case` dans les schémas JSON.
- `security.py:15` : `_generate_code` est « privée » (préfixe `_`) mais importée depuis un autre module (`register/service.py:8`). Enlever le `_` ou la déplacer.
- `core/admin.py:14-29` : annotée `-> User` mais renvoie `None` dans les deux cas ; passe `role="admin"` au lieu de `UserRole.admin` ; le log parle d'un « profile » qui n'existe pas ; `import logging` est placé entre le code et les imports.
- `main.py:28-33` : `except Exception` qui avale toute erreur au démarrage, y compris une base inaccessible. L'application démarre alors sans admin et sans signal clair.
- `config.py:25-30` : le validateur sur `"*"` transforme `""` en `None`, mais tous les champs sont requis et typés `str`/`int` : la valeur vide produit une erreur obscure. À retirer ou à limiter aux champs optionnels. Les `alias=` répétés sont inutiles : `pydantic-settings` lit déjà `DATABASE_URL` pour `database_url`. La variable `ENV` qui désigne le fichier `.env` est trompeuse (`ENV_FILE`).
- `shared/dependencies/auth.py:14-17` : un commentaire décrit une « variante sans erreur automatique » alors que le code juste en dessous n'en est pas une, et une ligne commentée est laissée.
- `auth/router.py:37` : commentaire « Debut de teste » : du code de test ne doit pas rester dans le routeur.
- Conventions de style inégales : espaces autour de `:` et `=`, indentation à 2 espaces dans `security.py:16`, lignes vides en fin de fichier. Ajouter **Ruff** (`ruff format` + `ruff check`) avec un pre-commit supprimerait toute cette catégorie de remarques.
- Imports inutilisés à nettoyer (Ruff `F401`), par exemple `datetime`, `UserRepository` et d'autres dans plusieurs routeurs et services.

### Gestion d'erreurs
- `main.py:45-47` : tous les `RequestValidationError` deviennent un 400 générique « Invalid request payload », sans dire quel champ est fautif. Cela rend le débogage côté client très difficile. Renvoyer `exc.errors()` (sans les valeurs sensibles).
- `main.py:50` : le handler est enregistré pour `fastapi.HTTPException` ; il faut `starlette.exceptions.HTTPException` pour que les 404/405 générés par le routage aient aussi le format `{"message": ...}`.

### Tests
- Un seul test (`test_register.py`) pour toute l'application. Aucun test sur l'authentification, les films, les règles 48 h/72 h, le stockage. C'est ce qui a laissé passer les bugs 1.1 à 1.4. Ajouter au minimum un test de chaque route, plus des tests unitaires de `SessionSchedulePolicy`.
- Les tests sont dans `app/tests/` alors que le README dit `tests/`.
- Les tests utilisent SQLite alors que la production est PostgreSQL ; le `gen_random_uuid` doit être simulé. Prévoir au moins un job CI sur PostgreSQL.

### Projet et documentation
- Le README est en retard : il cite `JWT_SECRET_KEY` (le code lit `SECRET_KEY`), un `.env.example` qui n'est pas dans le dépôt, `models/base.py` (le dossier est `model/`), un `pip install -e ".[dev]"` alors que les dépendances de dev sont dans `[dependency-groups]`, et il ne liste ni `admin` ni `auth`.
- `pyproject.toml` : `[project.scripts] feature = "feature:main"` et `src/feature/__init__.py` sont des restes du squelette `uv init`. `description = "Add your description here"`. Est-ce que `httpx2` est voulu ? Ce n'est pas le client `httpx` habituel ; à vérifier, car une dépendance mal orthographiée est un risque de supply chain. Les deux pilotes `asyncpg` et `psycopg` sont installés alors qu'un seul est utilisé.
- `.gitignore` n'ignore pas `*.db`, `.pytest_cache/`, `.ruff_cache/`.

---

## 4. Ce qui est bien fait
- Découpage en modules (`router` / `service` / `repository` / `schema` / `model`) clair et cohérent.
- SQLAlchemy 2 asynchrone utilisé proprement, `expire_on_commit=False`, `pool_pre_ping`.
- Rotation du refresh token avec stockage serveur du `jti` : bon choix de conception.
- Validation du contenu des vidéos par signature (« magic bytes ») et non seulement par l'extension ; nom de fichier généré par UUID (pas de traversée de chemin).
- Fixtures de test propres avec base isolée par test et reset du limiter.
- Migrations Alembic présentes et branchées dans l'entrypoint.

---

## 5. Ordre de correction proposé
1. 1.3 (route de suppression non protégée), 1.5 (login Swagger) et 1.6 (inscription sans vérification) : failles.
2. 1.1, 1.2, 1.4 : routes cassées. Ajouter les tests correspondants en même temps.
3. 2.1 (exceptions métier au lieu de `HTTPException`) : cela supprime la cause de 1.4.
4. 1.8 à 1.11 : stockage des vidéos.
5. Ruff + pre-commit, puis le reste de la section 3.
6. 2.5 (table `Screening`) si le besoin de plus de deux séances est réel.
