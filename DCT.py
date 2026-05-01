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


def integrate_text(img_path, text, img_text_out):
    img = cv2.imread(img_path)

    ycc = cv2.cvtColor(np.float32(img), cv2.COLOR_BGR2YCrCb) # Y chenal
    y = ycc[:, :, 0]

    h, w = y.shape

    new_h = (h + 7) // 8 * 8 # scale to 8
    new_w = (w + 7) // 8 * 8
    y = cv2.resize(y, (new_w, new_h))

    blocks = []
    for i in range(0, new_h, 8):
        for j in range(0, new_w, 8):
            blocks.append(y[i:i + 8, j:j + 8].copy())

    full_text = text + "FINALBLOW"
    bin_text = text_2_bin(full_text)
    total_bits = len(bin_text)
    bit_ind = 0

    print(f"Process integration of {total_bits} bits ({len(full_text)-9} symbs) ve started:")

    for block in blocks:
        dct = cv2.dct(block)

        for i in range(3, 7):
            for j in range(3, 7):
                if bit_ind >= total_bits:
                    break
                coeff = dct[i, j]
                new_coeff = coeff + (1 if bin_text[bit_ind] == '1' else -1) * 2
                dct[i, j] = new_coeff
                bit_ind += 1

        block[:] = cv2.idct(dct)

        if bit_ind >= total_bits:
            break

    # build img
    stego_y = np.zeros((new_h, new_w), dtype=np.float32)
    idx = 0
    for i in range(0, new_h, 8):
        for j in range(0, new_w, 8):
            stego_y[i:i + 8, j:j + 8] = blocks[idx]
            idx += 1

    stego_y = cv2.resize(stego_y, (w, h))
    ycc[:, :, 0] = stego_y

    result = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR)
    result = np.clip(result, 0, 255).astype(np.uint8)

    cv2.imwrite(img_text_out, result)
    print(f"____Text integrated to omg in path: {img_text_out}____")


def extract_text(img_path):
    img = cv2.imread(img_path)

    ycc = cv2.cvtColor(np.float32(img), cv2.COLOR_BGR2YCrCb)
    y = ycc[:, :, 0]

    h, w = y.shape
    new_h = (h + 7) // 8 * 8
    new_w = (w + 7) // 8 * 8
    y = cv2.resize(y, (new_w, new_h))

    bin_text = ""

    for i in range(0, new_h, 8):
        for j in range(0, new_w, 8):
            block = y[i:i+8, j:j+8]
            dct = cv2.dct(block)

            for x in range(3, 7):
                for y_pos in range(3, 7):
                    coeff = dct[x, y_pos]
                    bit = '1' if coeff > 0 else '0'
                    bin_text += bit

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
    print("____DCT-algorytm____\n")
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