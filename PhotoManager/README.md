# 📷 Gestionnaire de Photos - manage_photos.py

[← Retour à la liste des utilitaires](../README.md)

---

Script Python universel pour renommer automatiquement vos photos selon leurs métadonnées EXIF.

## ✨ Fonctionnalités

- 🔄 Renommage basé sur la date/heure de prise de vue (EXIF)
- ⏰ Correction automatique du décalage horaire (défaut: -1h)
- 🧠 **Gestion intelligente des conflits** : millisecondes ajoutées uniquement si nécessaire
- 🎯 Format lisible et triable: `AAAAMMJJ_HHMMSS.ext` (avec `_xxx` si conflit)
- 🔢 Système anti-doublon robuste (millisecondes EXIF ou compteur incrémental)
- 🧪 Mode test (dry-run) pour vérifier avant de renommer
- 🌳 Support du traitement récursif des sous-dossiers
- 🖥️ Compatible: **Windows, macOS, Linux**

## 📋 Prérequis

### Python
- Python 3.6 ou supérieur

### ExifTool
ExifTool doit être installé sur votre système :

**macOS:**
```bash
brew install exiftool
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt install libimage-exiftool-perl
```

**Windows:**
Télécharger depuis [https://exiftool.org/](https://exiftool.org/)

## 🚀 Installation

1. Télécharger le script `manage_photos.py`
2. Rendre le script exécutable (macOS/Linux):
```bash
chmod +x manage_photos.py
```

## 📖 Utilisation

### Syntaxe de base
```bash
python manage_photos.py [OPTIONS] [DOSSIER]
```

### Options disponibles

| Option | Description |
|--------|-------------|
| `--dry-run` | Mode test, affiche les changements sans renommer |
| `--offset HEURES` | Décalage horaire en heures (défaut: -1) |
| `--no-offset` | Désactiver le décalage horaire |
| `--recursive`, `-r` | Traiter les sous-dossiers récursivement |
| `--help`, `-h` | Afficher l'aide |

### Exemples d'utilisation

#### 1. Tester dans le dossier courant (avec correction -1h)
```bash
python manage_photos.py --dry-run
```

#### 2. Renommer les photos (avec correction -1h par défaut)
```bash
python manage_photos.py
```

#### 3. Renommer avec un décalage différent
```bash
# Correction de -2 heures
python manage_photos.py --offset -2 ~/Photos

# Correction de +1 heure
python manage_photos.py --offset 1 ~/Photos
```

#### 4. Sans décalage horaire
```bash
python manage_photos.py --no-offset ~/Photos
```

#### 5. Traiter récursivement tous les sous-dossiers
```bash
python manage_photos.py --recursive ~/Photos
```

#### 6. Tester avec décalage sur un dossier spécifique
```bash
python manage_photos.py --dry-run --offset -1 ~/Photos/Vacances
```

## 📁 Format de nommage

Le script génère des noms de fichiers au format :

```
AAAAMMJJ_HHMMSS[_millisecondes][_compteur].extension
```

### Exemples

| Avant | Après | Description |
|-------|-------|-------------|
| `IMG_1234.jpg` | `20180101_143020.jpg` | Photo du 1er janvier 2018 à 14h30:20 |
| `DSC_5678.jpg` | `20180101_143020_087.jpg` | Même photo avec millisecondes |
| `photo.jpg` | `20180101_143020_087_000.jpg` | Si fichier existe déjà |

## 🔒 Sécurité

### Mode --dry-run
⚠️ **TOUJOURS utiliser `--dry-run` en premier** pour vérifier les changements avant de renommer réellement vos photos.

```bash
# ÉTAPE 1: Tester d'abord
python manage_photos.py --dry-run ~/Photos

# ÉTAPE 2: Si le résultat est correct, renommer
python manage_photos.py ~/Photos
```

### Gestion des doublons
Le script ne remplace **JAMAIS** un fichier existant. Si un fichier avec le même nom existe déjà, un compteur est ajouté :
- `20180101_143020.jpg`
- `20180101_143020_000.jpg` (si le premier existe)
- `20180101_143020_001.jpg` (si le deuxième existe)

## 🎯 Cas d'usage typiques

### Corriger un décalage horaire d'appareil photo
Si votre appareil photo avait une heure incorrecte (ex: +1h à cause de l'heure d'été):

```bash
# Tester
python manage_photos.py --dry-run --offset -1 ~/Photos

# Appliquer
python manage_photos.py --offset -1 ~/Photos
```

### Organiser une collection de photos
Pour avoir un classement chronologique parfait :

```bash
# Traiter récursivement toutes les photos
python manage_photos.py --recursive ~/Photos

# Les photos seront triées automatiquement par date/heure
```

### Fusionner des photos de plusieurs appareils
Les photos de différents appareils auront un nommage cohérent basé sur leur date réelle de prise de vue.

## 🐛 Dépannage

### "exiftool n'est pas installé"
Installez exiftool selon votre système (voir section Prérequis).

### "Pas de métadonnées de date"
Certaines photos n'ont pas de métadonnées EXIF. Le script:
- Essaie d'abord `DateTimeOriginal`
- Puis `CreateDate`
- Enfin `FileModifyDate`
- Si aucune date n'est trouvée, la photo est ignorée

### Photos déjà renommées
Si vous relancez le script sur des photos déjà renommées, elles seront ignorées ou renommées avec un compteur `_000`, `_001`, etc.

## 📊 Métadonnées EXIF utilisées

Le script lit les métadonnées dans cet ordre de priorité :

1. **DateTimeOriginal** : Date de prise de vue originale
2. **CreateDate** : Date de création
3. **FileModifyDate** : Date de modification du fichier
4. **SubSecTimeOriginal** / **SubSecTime** : Millisecondes (optionnel)

## 🤝 Support

Pour toute question ou problème, vérifiez que :
- ✅ Python 3.6+ est installé : `python3 --version`
- ✅ ExifTool est installé : `exiftool -ver`
- ✅ Vous utilisez `--dry-run` pour tester d'abord

## 📝 Licence

Script libre d'utilisation pour usage personnel.

## ⚠️ Avertissement

Ce script modifie les noms de vos fichiers. Bien qu'il intègre des protections contre la perte de données :
- Utilisez toujours `--dry-run` en premier
- Faites une **sauvegarde** de vos photos précieuses avant toute opération massive
- Testez sur un petit échantillon avant de traiter toute votre collection

---

[← Retour à la liste des utilitaires](../README.md)

**Bon renommage ! 📸**
