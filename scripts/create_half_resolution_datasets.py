import json
import shutil
from pathlib import Path

import cv2

videos = ['video_1', 'video_2', 'video_3']

src_width = 768
src_height = 432
dst_width = 384
dst_height = 216

for video in videos:
    src_dir = Path(f'data/testF/{video}_skip1')
    dst_dir = Path(f'data/testF/{video}_skip1_half')

    dst_images_dir = dst_dir / 'images'
    dst_images_dir.mkdir(parents=True, exist_ok=True)

    # Réduire les images
    for img_path in sorted((src_dir / 'images').glob('*.jpg')):
        img = cv2.imread(str(img_path))
        if img is None:
            raise ValueError(f'Image illisible : {img_path}')

        small = cv2.resize(
            img,
            (dst_width, dst_height),
            interpolation=cv2.INTER_AREA,
        )
        cv2.imwrite(str(dst_images_dir / img_path.name), small)

    # Adapter les annotations
    with open(src_dir / 'annotations.json', 'r', encoding='utf-8') as f:
        annotations = json.load(f)

    for image_info in annotations.get('images', []):
        image_info['width'] = dst_width
        image_info['height'] = dst_height

    for annotation in annotations.get('annotations', []):
        if 'bbox' in annotation:
            annotation['bbox'] = [
                value / 2 for value in annotation['bbox']
            ]

        if 'segmentation' in annotation:
            new_segmentation = []
            for polygon in annotation['segmentation']:
                new_segmentation.append([
                    value / 2 for value in polygon
                ])
            annotation['segmentation'] = new_segmentation

    with open(dst_dir / 'annotations.json', 'w', encoding='utf-8') as f:
        json.dump(annotations, f, indent=2)

    # Créer seqinfo.ini
    seqinfo = f"""[Sequence]
name={video}_skip1_half
frameRate=10
seqLength=8
imWidth={dst_width}
imHeight={dst_height}
"""

    with open(dst_dir / 'seqinfo.ini', 'w', encoding='utf-8') as f:
        f.write(seqinfo)

    print(f'Dataset créé : {dst_dir}')