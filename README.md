# TikTok Autonomous Factory (MVP gratuit)

Générateur expérimental de vidéos verticales 3D low-poly avec Three.js, eSpeak NG et FFmpeg.
Le rendu est exécuté sur GitHub Actions (runner Linux CPU, sans GPU dédié).

## Ce que fait cette première version
- Génère 3 histoires courtes à partir d'une banque de scénarios locale (aucune API payante).
- Construit une scène 3D procédurale avec personnages cubiques, rue, maisons et caméra animée.
- Produit une voix française avec eSpeak NG.
- Ajoute la voix à la vidéo et exporte en MP4 720x1280.
- Déclenche la production chaque jour via GitHub Actions et conserve les MP4 comme artefacts pendant 7 jours.

## Limites honnêtes
- C'est un MVP visuel : personnages et mouvements simples, pas encore au niveau des meilleurs comptes « Dans cette ville ».
- La banque d'histoires est locale : aucune IA générative n'est appelée, afin de garantir 0 € et éviter une API gratuite instable.
- La publication publique automatique TikTok n'est pas incluse. L'API officielle exige une application autorisée et auditée pour lever les restrictions de visibilité; une application non auditée publie en privé uniquement.
- GitHub Actions gratuit et illimité concerne les runners standards des dépôts publics. Le dépôt et son code seront donc publics. Ne mettez jamais de secrets dans le code.

## Lancer localement sous Windows 10/11
Prérequis : Git, Node.js 20+, Python 3.11+, FFmpeg et eSpeak NG installés et accessibles dans PATH.

```powershell
git clone https://github.com/VOTRE-PSEUDO/tiktok-autonomous-factory.git
cd tiktok-autonomous-factory
npm install
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate.py --count 1
```

Résultat dans `output/`.

## Installation GitHub
1. Créez un dépôt GitHub **Public** nommé `tiktok-autonomous-factory`.
2. Envoyez tous les fichiers de ce projet dans le dépôt.
3. Ouvrez Actions et activez les workflows.
4. Lancez `Daily video factory` avec `Run workflow` pour un premier test.
5. Ouvrez le run terminé, puis téléchargez l'artefact `tiktok-videos`.

Le workflow planifié tourne à 10:00 heure de Séoul (01:00 UTC). GitHub peut retarder les tâches planifiées en période de charge.

## Modifier les idées
Éditez `stories.json`. Chaque entrée contient un titre, une narration et un type de scène.
