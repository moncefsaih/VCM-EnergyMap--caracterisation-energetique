
from pathlib import Path

videos = ['video_1', 'video_2', 'video_3']

src_width = 768
src_height = 432
dst_width = 384
dst_height = 216

src_frame_size = int(src_width * src_height * 1.5 * 2)
dst_frame_size = int(dst_width * dst_height * 1.5 * 2)

for video in videos:
    src = Path(f'data/testF/{video}_skip1.yuv')
    dst = Path(f'data/testF/{video}_skip1_half.yuv')

    with src.open('rb') as f_in, dst.open('wb') as f_out:
        for _ in range(8):
            frame = f_in.read(src_frame_size)
            if len(frame) != src_frame_size:
                raise ValueError(f'Image incomplète dans {src}')

            y_plane_size = src_width * src_height * 2
            u_plane_size = src_width * src_height // 4 * 2
            v_plane_size = src_width * src_height // 4 * 2

            y = frame[:y_plane_size]
            u = frame[y_plane_size:y_plane_size + u_plane_size]
            v = frame[y_plane_size + u_plane_size:]

            # Réduction simple : garder une ligne sur deux et un pixel sur deux
            y_small = bytearray()
            u_small = bytearray()
            v_small = bytearray()

            for row in range(dst_height):
                src_row = row * 2
                y_row = y[src_row * src_width * 2:(src_row + 1) * src_width * 2]
                for col in range(dst_width):
                    src_col = col * 2
                    y_small.extend(y_row[src_col * 2:(src_col + 1) * 2])

            for row in range(dst_height // 2):
                src_row = row * 2
                u_row = u[src_row * (src_width // 2) * 2:(src_row + 1) * (src_width // 2) * 2]
                v_row = v[src_row * (src_width // 2) * 2:(src_row + 1) * (src_width // 2) * 2]
                for col in range(dst_width // 2):
                    src_col = col * 2
                    u_small.extend(u_row[src_col * 2:(src_col + 1) * 2])
                    v_small.extend(v_row[src_col * 2:(src_col + 1) * 2])

            f_out.write(y_small)
            f_out.write(u_small)
            f_out.write(v_small)

    print(f'Fichier créé : {dst}')