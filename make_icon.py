from PIL import Image
import os

png_path = 'logo.png'
ico_path = 'logo.ico'

if os.path.exists(png_path):
    img = Image.open(png_path)
    img.save(ico_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
    print("Successfully converted logo.png to logo.ico")
else:
    print("logo.png not found!")
