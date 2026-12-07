
from PIL import Image

img = Image.open("download(1).jpeg")
img.save("download(1).ico", format="ICO")

print("Conversion successful!")
