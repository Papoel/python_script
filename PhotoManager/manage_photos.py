#!/usr/bin/env python3
"""
Script universel de gestion et renommage de photos basé sur les métadonnées EXIF.
Compatible: Windows, macOS, Linux

Nécessite: 
- Python 3.6+
- exiftool installé sur le système

Installation exiftool:
- macOS: brew install exiftool
- Linux: sudo apt install libimage-exiftool-perl
- Windows: https://exiftool.org/

Usage:
    python manage_photos.py [OPTIONS] [DIRECTORY]

Options:
    --dry-run           Mode test, affiche les changements sans renommer
    --offset HOURS      Décalage horaire en heures (défaut: -1)
    --no-offset         Désactiver le décalage horaire
    --recursive, -r     Traiter les sous-dossiers récursivement
    --help, -h          Afficher cette aide
    
Exemples:
    python manage_photos.py --dry-run
    python manage_photos.py --offset -1 ~/Photos
    python manage_photos.py --no-offset --recursive /chemin/photos
"""

import os
import sys
import argparse
import subprocess
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple, List


class PhotoRenamer:
    """Gestionnaire de renommage de photos basé sur EXIF."""
    
    # Extensions de photos supportées
    PHOTO_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}
    
    def __init__(self, offset_hours: int = -1, dry_run: bool = False):
        """
        Initialiser le renommeur de photos.
        
        Args:
            offset_hours: Décalage horaire à appliquer (défaut: -1h)
            dry_run: Mode test sans renommage réel
        """
        self.offset_hours = offset_hours
        self.dry_run = dry_run
        self.renamed_count = 0
        self.skipped_count = 0
        self.error_count = 0
        
    def check_exiftool(self) -> bool:
        """Vérifier si exiftool est installé."""
        try:
            subprocess.run(['exiftool', '-ver'], 
                         capture_output=True, 
                         check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def get_exif_date(self, filepath: Path) -> Optional[str]:
        """
        Extraire la date de prise de vue depuis les métadonnées EXIF.
        
        Args:
            filepath: Chemin vers le fichier photo
            
        Returns:
            Date au format "YYYY:MM:DD HH:MM:SS" ou None
        """
        # Essayer plusieurs champs EXIF possibles
        exif_tags = ['DateTimeOriginal', 'CreateDate', 'FileModifyDate']
        
        for tag in exif_tags:
            try:
                result = subprocess.run(
                    ['exiftool', '-s', '-s', '-s', f'-{tag}', str(filepath)],
                    capture_output=True,
                    text=True,
                    check=True
                )
                date_str = result.stdout.strip()
                
                if date_str and len(date_str) >= 19:
                    # Vérifier le format: YYYY:MM:DD HH:MM:SS
                    if re.match(r'\d{4}:\d{2}:\d{2} \d{2}:\d{2}:\d{2}', date_str):
                        return date_str
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        
        return None
    
    def get_subsec(self, filepath: Path) -> Optional[str]:
        """
        Extraire les millisecondes si disponibles.
        
        Args:
            filepath: Chemin vers le fichier photo
            
        Returns:
            Millisecondes (3 chiffres) ou None
        """
        subsec_tags = ['SubSecTimeOriginal', 'SubSecTime']
        
        for tag in subsec_tags:
            try:
                result = subprocess.run(
                    ['exiftool', '-s', '-s', '-s', f'-{tag}', str(filepath)],
                    capture_output=True,
                    text=True,
                    check=True
                )
                subsec = result.stdout.strip()
                
                if subsec and subsec.isdigit():
                    # Limiter à 3 chiffres
                    return subsec[:3].zfill(3)
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        
        return None
    
    def apply_offset(self, date_str: str) -> str:
        """
        Appliquer le décalage horaire à une date EXIF.
        
        Args:
            date_str: Date au format "YYYY:MM:DD HH:MM:SS"
            
        Returns:
            Date ajustée au même format
        """
        if self.offset_hours == 0:
            return date_str
        
        try:
            # Parser la date EXIF
            dt = datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
            
            # Appliquer le décalage
            dt_adjusted = dt + timedelta(hours=self.offset_hours)
            
            # Retourner au format EXIF
            return dt_adjusted.strftime("%Y:%m:%d %H:%M:%S")
        except ValueError:
            return date_str
    
    def generate_new_filename(self, date_str: str, subsec: Optional[str], 
                            extension: str) -> str:
        """
        Générer le nouveau nom de fichier.
        
        Args:
            date_str: Date au format "YYYY:MM:DD HH:MM:SS"
            subsec: Millisecondes optionnelles
            extension: Extension du fichier
            
        Returns:
            Nouveau nom de fichier (sans chemin)
        """
        # Retirer tous les caractères non-numériques
        date_clean = re.sub(r'[:\s]', '', date_str)
        
        # Extraire date et heure: AAAAMMJJHHMMSS
        date_part = date_clean[:8]   # AAAAMMJJ
        time_part = date_clean[8:14]  # HHMMSS
        
        # Construire le nom de base
        base_name = f"{date_part}_{time_part}"
        
        # Ajouter les millisecondes si disponibles
        if subsec:
            base_name += f"_{subsec}"
        
        return f"{base_name}{extension}"
    
    def find_unique_filename(self, directory: Path, base_name: str, 
                           subsec: Optional[str], extension: str) -> Tuple[Path, str]:
        """
        Trouver un nom de fichier unique avec gestion intelligente des conflits.
        
        Logique:
        1. Essayer d'abord sans millisecondes: AAAAMMJJ_HHMMSS.ext
        2. Si conflit et millisecondes disponibles: AAAAMMJJ_HHMMSS_xxx.ext
        3. Si toujours conflit ou pas de millisecondes: AAAAMMJJ_HHMMSS_000.ext
        
        Args:
            directory: Répertoire de destination
            base_name: Nom de base (AAAAMMJJ_HHMMSS)
            subsec: Millisecondes optionnelles
            extension: Extension du fichier
            
        Returns:
            Tuple (chemin complet unique, nom final du fichier)
        """
        # Essayer d'abord sans millisecondes
        base_filename = f"{base_name}{extension}"
        filepath = directory / base_filename
        
        if not filepath.exists():
            return filepath, base_filename
        
        # Conflit détecté : essayer avec millisecondes si disponibles
        if subsec:
            subsec_filename = f"{base_name}_{subsec}{extension}"
            subsec_filepath = directory / subsec_filename
            if not subsec_filepath.exists():
                return subsec_filepath, subsec_filename
        
        # Toujours un conflit : utiliser un compteur
        counter = 0
        while filepath.exists():
            counter_str = f"{counter:03d}"
            counter_filename = f"{base_name}_{counter_str}{extension}"
            filepath = directory / counter_filename
            counter += 1
        
        return filepath, filepath.name
    
    def rename_photo(self, filepath: Path) -> bool:
        """
        Renommer une photo selon ses métadonnées EXIF.
        
        Args:
            filepath: Chemin vers la photo à renommer
            
        Returns:
            True si succès, False sinon
        """
        filename = filepath.name
        
        # Extraire la date EXIF
        date_taken = self.get_exif_date(filepath)
        
        if not date_taken:
            print(f"⏭️  Ignoré: {filename} (pas de métadonnées de date)")
            self.skipped_count += 1
            return False
        
        # Appliquer le décalage horaire
        date_adjusted = self.apply_offset(date_taken)
        
        # Extraire les millisecondes
        subsec = self.get_subsec(filepath)
        
        # Générer le nom de base (sans millisecondes)
        extension = filepath.suffix.lower()
        date_clean = re.sub(r'[:\s]', '', date_adjusted)
        date_part = date_clean[:8]   # AAAAMMJJ
        time_part = date_clean[8:14]  # HHMMSS
        base_name = f"{date_part}_{time_part}"
        
        # Vérifier si le fichier a déjà un nom correct
        # Accepter: AAAAMMJJ_HHMMSS ou AAAAMMJJ_HHMMSS_xxx
        current_name_normalized = filepath.stem + extension
        base_filename = f"{base_name}{extension}"
        
        # Le fichier est correct s'il correspond au format de base
        # ou au format avec millisecondes/compteur
        if current_name_normalized == base_filename:
            print(f"✓ {filename} (déjà correctement nommé)")
            self.skipped_count += 1
            return False
        
        # Vérifier aussi si c'est déjà au format avec millisecondes
        if subsec:
            subsec_filename = f"{base_name}_{subsec}{extension}"
            if current_name_normalized == subsec_filename:
                print(f"✓ {filename} (déjà correctement nommé)")
                self.skipped_count += 1
                return False
        
        # Trouver un nom unique avec gestion intelligente des conflits
        new_filepath, new_filename = self.find_unique_filename(filepath.parent, base_name, subsec, extension)
        
        # Affichage
        if self.dry_run:
            print(f"📷 {filename}")
            print(f"   📅 Date EXIF: {date_taken}")
            if self.offset_hours != 0:
                print(f"   ⏰ Ajustée: {date_adjusted} ({self.offset_hours:+d}h)")
            print(f"   → {new_filepath.name}")
        else:
            try:
                filepath.rename(new_filepath)
                print(f"✅ {filename}")
                print(f"   → {new_filepath.name}")
            except Exception as e:
                print(f"❌ Erreur: {filename} - {e}")
                self.error_count += 1
                return False
        
        self.renamed_count += 1
        return True
    
    def process_directory(self, directory: Path, recursive: bool = False) -> None:
        """
        Traiter tous les fichiers photos dans un répertoire.
        
        Args:
            directory: Répertoire à traiter
            recursive: Traiter récursivement les sous-dossiers
        """
        if not directory.exists() or not directory.is_dir():
            print(f"❌ Erreur: Le dossier '{directory}' n'existe pas")
            return
        
        # Afficher les paramètres
        print(f"📁 Analyse du dossier: {directory}")
        if self.dry_run:
            print("🔍 MODE TEST activé - Aucun fichier ne sera renommé")
        if self.offset_hours != 0:
            print(f"⏰ Décalage horaire appliqué: {self.offset_hours:+d}h")
        print("━" * 60)
        print()
        
        # Collecter les fichiers
        if recursive:
            files = [f for f in directory.rglob('*') 
                    if f.is_file() and f.suffix in self.PHOTO_EXTENSIONS]
        else:
            files = [f for f in directory.iterdir() 
                    if f.is_file() and f.suffix in self.PHOTO_EXTENSIONS]
        
        # Trier par nom pour un traitement prévisible
        files.sort()
        
        if not files:
            print("⚠️  Aucune photo trouvée dans ce dossier")
            return
        
        # Traiter chaque fichier
        for filepath in files:
            self.rename_photo(filepath)
        
        # Afficher le résumé
        print()
        print("━" * 60)
        print("📊 Résumé:")
        if self.dry_run:
            print(f"   • Fichiers à renommer: {self.renamed_count}")
        else:
            print(f"   • Fichiers renommés: {self.renamed_count}")
        print(f"   • Fichiers ignorés: {self.skipped_count}")
        print(f"   • Erreurs: {self.error_count}")
        
        if self.dry_run:
            print()
            print("💡 Pour effectuer le renommage réel, relancez sans --dry-run")


def main():
    """Point d'entrée principal du script."""
    parser = argparse.ArgumentParser(
        description="Renommer les photos selon leurs métadonnées EXIF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  %(prog)s --dry-run
  %(prog)s --offset -1 ~/Photos
  %(prog)s --no-offset --recursive /chemin/photos
        """
    )
    
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Répertoire à traiter (défaut: répertoire courant)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Mode test, affiche les changements sans renommer'
    )
    
    parser.add_argument(
        '--offset',
        type=int,
        default=-1,
        help='Décalage horaire en heures (défaut: -1)'
    )
    
    parser.add_argument(
        '--no-offset',
        action='store_true',
        help='Désactiver le décalage horaire'
    )
    
    parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='Traiter les sous-dossiers récursivement'
    )
    
    args = parser.parse_args()
    
    # Gérer --no-offset
    offset = 0 if args.no_offset else args.offset
    
    # Créer le renommeur
    renamer = PhotoRenamer(offset_hours=offset, dry_run=args.dry_run)
    
    # Vérifier exiftool
    if not renamer.check_exiftool():
        print("❌ Erreur: exiftool n'est pas installé")
        print("📦 Installation:")
        print("   • macOS: brew install exiftool")
        print("   • Linux: sudo apt install libimage-exiftool-perl")
        print("   • Windows: https://exiftool.org/")
        sys.exit(1)
    
    # Traiter le répertoire
    directory = Path(args.directory).resolve()
    renamer.process_directory(directory, recursive=args.recursive)


if __name__ == "__main__":
    main()
