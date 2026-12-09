import json
import shutil
from pathlib import Path

src_root = Path('data/testF/video_3')
dst_root = Path('data/testF/video_3_skip1')

src_images = src_root / 'images'
dst_images = dst_root / 'images'
dst_images.mkdir(parents=True, exist_ok=True)

with open(src_root / 'annotations.json', 'r') as f:
    data = json.load(f)

images = data['images']
keep_images = images[::2]
keep_ids = {img['id'] for img in keep_images}

new_data = {
    'info': data.get('info', {}),
    'licenses': data.get('licenses', []),
    'categories': data.get('categories', []),
    'images': keep_images,
    'annotations': [
        ann for ann in data.get('annotations', [])
        if ann['image_id'] in keep_ids
    ],
}

for img in keep_images:
    file_name = img['file_name']
    src_file = src_images / file_name
    dst_file = dst_images / file_name
    shutil.copy2(src_file, dst_file)

with open(dst_root / 'annotations.json', 'w') as f:
    json.dump(new_data, f, indent=2)

print(f'Images conservées : {len(keep_images)}')
print(f'Annotations conservées : {len(new_data["annotations"])}')
print(f'Dataset créé dans : {dst_root}')