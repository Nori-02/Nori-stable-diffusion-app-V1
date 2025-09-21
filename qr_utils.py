from os import path, makedirs, make

def generate_qr(image_path, output_dir):
    makedirs(output_dir, exist_ok=True)
    qr = make(f"file://{path.abspath(image_path)}")
    qr_filename = path.join(output_dir, path.basename(image_path).replace(".png", "_qr.png"))
    qr.save(qr_filename)
    return qr_filename
