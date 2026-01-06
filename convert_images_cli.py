
import os
from PIL import Image
import pillow_heif
from concurrent.futures import ProcessPoolExecutor



SUPPORTED_INPUTS = ['heic', 'heif', 'jpg', 'jpeg', 'png', 'bmp', 'tiff']
SUPPORTED_OUTPUTS = ['jpg', 'jpeg', 'png', 'bmp', 'tiff']



def choose_output_format():
    print("Vyberte výstupní formát:")
    for idx, opt in enumerate(SUPPORTED_OUTPUTS, 1):
        print(f"{idx}. {opt}")
    while True:
        try:
            choice = int(input("Zadejte číslo volby: "))
            if 1 <= choice <= len(SUPPORTED_OUTPUTS):
                return SUPPORTED_OUTPUTS[choice - 1]
        except ValueError:
            pass
        print("Neplatná volba, zkuste to znovu.")

def get_jpg_quality():
    try:
        q = int(input("Zadejte kvalitu JPG (1-95, výchozí 90): ") or 90)
        if 1 <= q <= 95:
            return q
    except ValueError:
        pass
    print("Používám výchozí kvalitu 90.")
    return 90

def find_supported_images(input_dir):
    return [f for f in os.listdir(input_dir)
            if os.path.isfile(os.path.join(input_dir, f))
            and os.path.splitext(f)[1][1:].lower() in SUPPORTED_INPUTS]


def convert_image(filename, input_dir, output_dir, output_type, quality):
    input_path = os.path.join(input_dir, filename)
    output_filename = os.path.splitext(filename)[0] + '.' + output_type
    output_path = os.path.join(output_dir, output_filename)
    try:
        ext = os.path.splitext(filename)[1][1:].lower()
        if ext in ['heic', 'heif']:
            heif_file = pillow_heif.read_heif(input_path)
            image = Image.frombytes(heif_file.mode, heif_file.size, heif_file.data, "raw")
        else:
            image = Image.open(input_path)
        save_kwargs = {"format": output_type.upper()}
        if output_type in ['jpg', 'jpeg']:
            save_kwargs["quality"] = quality
        image.save(output_path, **save_kwargs)
        return f"Převedeno: {filename} -> {output_filename}"
    except Exception as e:
        return f"Chyba při převodu {filename}: {e}"

def batch_convert_images(input_dir, output_dir, output_type, quality):
    files = find_supported_images(input_dir)
    if not files:
        print("Ve složce nebyly nalezeny žádné podporované obrázky.")
        return
    print(f"Nalezeno {len(files)} obrázků ke konverzi.")
    os.makedirs(output_dir, exist_ok=True)
    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(convert_image, f, input_dir, output_dir, output_type, quality) for f in files]
        for future in futures:
            print(future.result())



def main():
    output_type = choose_output_format()
    input_dir = 'Input'
    output_dir = 'Output'
    quality = get_jpg_quality() if output_type in ['jpg', 'jpeg'] else 90
    batch_convert_images(input_dir, output_dir, output_type, quality)

if __name__ == "__main__":
    main()
