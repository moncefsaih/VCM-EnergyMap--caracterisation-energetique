from pathlib import Path

src = Path('data/testF/video_3.yuv')
dst = Path('data/testF/video_3_skip1.yuv')

width = 768
height = 432
frame_size = int(width * height * 1.5 * 2)

with src.open('rb') as f_in, dst.open('wb') as f_out:
    frame_index = 0
    while True:
        frame = f_in.read(frame_size)
        if not frame:
            break
        if frame_index % 2 == 0:
            f_out.write(frame)
        frame_index += 1

print(f'Images écrites : {(frame_index + 1) // 2}')
print(f'Fichier créé : {dst}')