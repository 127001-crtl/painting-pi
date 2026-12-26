import gmpy2
import numpy as np
from PIL import Image


def pi_fraction_bytes(num_bytes: int) -> bytes:
    """Return the first num_bytes of pi's fractional part."""
    if num_bytes < 0:
        raise ValueError("num_bytes must be non-negative")
    if num_bytes == 0:
        return b""

    target_bits = num_bytes * 8
    scale = gmpy2.mpz(1) << target_bits
    guard_bits = 128

    with gmpy2.context(gmpy2.get_context()) as ctx:
        while True:
            ctx.precision = target_bits + guard_bits

            ctx.round = gmpy2.RoundDown
            lower = int(gmpy2.floor((gmpy2.const_pi() - 3) * scale))

            ctx.round = gmpy2.RoundUp
            upper = int(gmpy2.floor((gmpy2.const_pi() - 3) * scale))

            if lower == upper:
                return lower.to_bytes(num_bytes, "big")

            guard_bits *= 2


def main() -> None:
    width, height = 512, 512
    num_pixels = width * height

    print("Calculating pi bytes...", flush=True)
    raw_bytes = pi_fraction_bytes(num_pixels * 3)

    img_array = np.frombuffer(raw_bytes, dtype=np.uint8).reshape(
        (height, width, 3)
    )
    Image.fromarray(img_array, mode="RGB").save("pi_hex_fast.png")
    print("Saved pi_hex_fast.png")


if __name__ == "__main__":
    main()
