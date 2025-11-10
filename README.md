# 🛠️ Collection d'Utilitaires Scripts

Collection de scripts utilitaires pour diverses tâches d'automatisation et de gestion de fichiers.

## 📚 Utilitaires Disponibles

### 📷 [PhotoManager](./PhotoManager/)

**Gestionnaire automatique de photos basé sur métadonnées EXIF**

Renomme automatiquement vos photos selon leur date de prise de vue avec correction de décalage horaire et gestion intelligente des doublons.

**Fonctionnalités principales :**
- Format de nommage chronologique : `AAAAMMJJ_HHMMSS_millisecondes.ext`
- Correction automatique du décalage horaire (défaut: -1h)
- Protection anti-doublon avec compteur incrémental
- Mode test (dry-run) pour vérification avant renommage
- Support récursif des sous-dossiers
- Compatible : Windows, macOS, Linux

**Utilisation rapide :**
```bash
cd PhotoManager
python3 manage_photos.py --dry-run          # Tester
python3 manage_photos.py ~/Photos           # Renommer
```

📖 [Documentation complète →](./PhotoManager/README.md)

---

## 🚀 Installation Générale

### Prérequis Communs

**Python 3.6+**
```bash
python3 --version
```

**ExifTool** (requis pour PhotoManager)
```bash
# macOS
brew install exiftool

# Linux
sudo apt install libimage-exiftool-perl

# Windows
# Télécharger depuis https://exiftool.org/
```

## 📁 Structure du Projet

```
scripts/
├── README.md                    # Ce fichier - Index général
├── PhotoManager/
│   ├── README.md               # Documentation PhotoManager
│   └── manage_photos.py        # Script de gestion de photos
└── [Futurs utilitaires...]
```

## 🤝 Contribution

Chaque utilitaire est documenté individuellement dans son propre dossier. Consultez le README spécifique pour les détails d'utilisation.

## 📝 Convention de Nommage

Chaque nouveau script utilitaire doit :
1. Avoir son propre dossier avec un nom en PascalCase
2. Contenir un `README.md` détaillé
3. Être listé dans ce README parent avec :
   - Un lien vers son dossier
   - Une courte description
   - Les fonctionnalités principales
   - Un exemple d'utilisation rapide

## ⚠️ Avertissement

Ces scripts peuvent modifier vos fichiers. Toujours :
- ✅ Lire la documentation spécifique avant utilisation
- ✅ Utiliser les modes de test (--dry-run) quand disponibles
- ✅ Faire des sauvegardes de vos données importantes

---

**Dernière mise à jour :** 10 novembre 2025
