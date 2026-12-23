import os
import sys
from pdf2image import convert_from_path, pdfinfo_from_path
from PIL import Image

# Dossiers montés par docker-compose.yml
input_dir = 'input'
output_root = 'output'

DPI = 600
GROUP_SIZE = 3


def process_pdf(pdf_path):
    name = os.path.splitext(os.path.basename(pdf_path))[0]

    # Répertoire pour stocker les images des pages
    output_dir = os.path.join(output_root, name, 'images_pages')
    os.makedirs(output_dir, exist_ok=True)

    concat_output_dir = os.path.join(output_root, name, 'images_concatenees')
    os.makedirs(concat_output_dir, exist_ok=True)

    # Convertir chaque page du PDF en image haute résolution (600 DPI),
    # une à la fois : tout garder en mémoire demanderait ~100 Mo par page
    print(f"Conversion de {pdf_path} en images...")
    num_pages = pdfinfo_from_path(pdf_path)['Pages']

    image_paths = []
    for number in range(1, num_pages + 1):
        page = convert_from_path(pdf_path, dpi=DPI, first_page=number, last_page=number)[0]
        img_path = os.path.join(output_dir, f'page_{number:03d}.png')
        page.save(img_path, 'PNG')
        image_paths.append(img_path)

    # Regrouper les images par 3 et concaténer
    for start in range(0, len(image_paths), GROUP_SIZE):
        group_images = [Image.open(path) for path in image_paths[start:start + GROUP_SIZE]]

        # Calcul de la largeur et de la hauteur totale
        max_width = max(img.width for img in group_images)
        total_height = sum(img.height for img in group_images)

        # Nouvelle image blanche (fond blanc)
        new_img = Image.new('RGB', (max_width, total_height), color=(255, 255, 255))

        # Coller les images les unes sous les autres
        y_offset = 0
        for img in group_images:
            new_img.paste(img, (0, y_offset))
            y_offset += img.height
            img.close()

        # Sauvegarde de l'image concaténée
        concat_path = os.path.join(concat_output_dir, f'concat_{start // GROUP_SIZE + 1:02d}.png')
        new_img.save(concat_path, 'PNG')
        print(f'Image concaténée sauvegardée : {concat_path}')


# PDF donnés en arguments, sinon tous ceux du dossier input/
pdf_paths = sys.argv[1:]
if not pdf_paths and os.path.isdir(input_dir):
    pdf_paths = [os.path.join(input_dir, f) for f in sorted(os.listdir(input_dir)) if f.lower().endswith('.pdf')]

if not pdf_paths:
    sys.exit(f"Aucun PDF trouvé : déposez vos fichiers dans {input_dir}/ ou passez leur chemin en argument.")

# Un PDF illisible n'empêche pas de traiter les autres
failed = 0
for path in pdf_paths:
    try:
        process_pdf(path)
    except Exception as e:
        failed += 1
        print(f"Échec pour {path} : {e}", file=sys.stderr)

if failed:
    sys.exit(1)
print("Traitement terminé.")
