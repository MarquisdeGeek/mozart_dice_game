
from tkinter import Label
from PIL import Image, ImageTk 


class Renderer:
            
    @staticmethod
    def create_image(stream):

        scale = 4
 
        img_path = stream.write('musicxml.png')

        # Load and resize image using Pillow
        original = Image.open(img_path)
        resized = original.resize((original.width // scale, original.height // scale), Image.LANCZOS)  # High quality scaling

        # Embed tkinter image inside guizero
        tk_img = ImageTk.PhotoImage(resized)

        return tk_img


    @staticmethod
    def add_label(parent, tk_img):
        tk_label = Label(parent.tk, image=tk_img)
        tk_label.image = tk_img  # Keep reference
        tk_label.pack()

        return tk_label

