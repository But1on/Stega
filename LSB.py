import cv2
import numpy as np


def text_2_bin(text):
    return ''.join(format(ord(el), '08b') for el in text)


def bin_2_text(text_bin):
    text = ''
    for i in range(0, len(text_bin), 8):
        byte = text_bin[i:i + 8]
        if len(byte) == 8:
            text += chr(int(byte, 2))
    return text


def integrate_text(img_path, text, img_path_output):
    img = cv2.imread(img_path)
    full_text = text + "FINALBLOW"
    bin_text = text_2_bin(full_text)
    total_bits = len(bin_text)

    height, width = img.shape[:2]
    max_bits = height * width * 3

    if total_bits > max_bits:
        print(f"Text bigger rather {max_bits//8 - 10} symbs.")
        return

    print(f"Process integration of {total_bits} bits ({len(full_text)-9} symbs) ve started:")

    bit_ind = 0
    img = img.copy()

    for y in range(height):
        for x in range(width):
            for c in range(3): # RGB
                if bit_ind < total_bits:
                    pixel = int(img[y, x, c])
                    new_pixel = pixel & 0xFE # null latest bit
                    new_pixel = new_pixel | int(bin_text[bit_ind]) # встраивание нужного пикселя

                    img[y, x, c] = new_pixel
                    bit_ind += 1
                else:
                    cv2.imwrite(img_path_output, img)
                    print(f"\n____Text integrated to omg in path: {img_path_output}____")
                    return

    cv2.imwrite(img_path_output, img)
    print(f"\n____Text integrated to omg in path: {img_path_output}____")
    return


def extract_text(img_path):
    img = cv2.imread(img_path)
    bin_text = ""
    height, width = img.shape[:2]

    print("Process extraction of text ve started: ")

    for y in range(height):
        for x in range(width):
            for c in range(3):
                pixel = int(img[y, x, c])
                bit = pixel & 1 # lowest bit
                bin_text += str(bit)

                if len(bin_text) % 8 == 0: # every 8-bit
                    recent_text = bin_2_text(bin_text[-80:]) # last 10 symbs
                    if "FINALBLOW" in recent_text:
                        full_text = bin_2_text(bin_text)
                        end_pos = full_text.find("FINALBLOW")
                        print("\n____Message extracted____")
                        return full_text[:end_pos]
    
    print("\n____Couldnt find the end of msg____")
    return bin_2_text(bin_text)


# --------------------------------------------------------------------------------------


if __name__ == "__main__":
    print("____LSB-algorytm____\n")
    choice = input("Choose:\n1 - Integrate\n2 - Extract\nYour choice: ").strip()

    if choice == "1":
        img_path = input("\nPath to img: ").strip()
        secret = input("Enter secret text: ")
        out_path = input("Out path to img: ").strip()

        if not out_path.lower().endswith(('.png', '.bmp')):
            out_path += ".bmp"

        integrate_text(img_path, secret, out_path)

    elif choice == "2":
        img_path = input("\nPath to img with text: ").strip()
        result = extract_text(img_path)
        
        if result:
            print("_"*25,"\nYour secret text:")
            print(result)
            print("_"*25)
        else:
            print("No tetx.")
    else:
        print("Wrong choice")