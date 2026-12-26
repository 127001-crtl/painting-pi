# Extracting the Fractional Digits of π Using Arbitrary-Precision Arithmetic
## Painting Pi
![Pi hex visualization](pi_hex_fast.png)

### Overview: 
This function extracts the first (n) bytes of the fractional part of π using arbitrary-precision arithmetic.
Rather than calculating individual decimal or hexadecimal digits, it calculates π as a high-precision numerical value, isolates its fractional component, and converts that fraction into a binary integer.
The resulting integer is then represented as a sequence of bytes.
The implementation uses `gmpy2`, a Python library providing efficient arbitrary-precision arithmetic through the GNU MP and MPFR libraries.
### Installation
```
git clone https://github.com/127001-crtl/painting-pi.git
cd painting-pi
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install gmpy2 numpy Pillow
python web_server.py
```

### The Mathematical Principle

We begin with the decimal representation of π:

[
\pi = 3.141592653589793\ldots
]
and \therefore the fractional component can be written as [
{\pi} = \pi - 3
]

Our objective is to extract the first (n) bytes of this fractional component.

Since one byte contains 8 bits, extracting (n) bytes requires:

[
b = 8n
]

bits of precision.

We introduce a scaling factor:

[
S = 2^{8n}
]

Multiplying the fractional component by this scaling factor gives:

[
X = (\pi-3)\times 2^{8n}
]

Taking the floor produces an integer:

[
N = \left\lfloor(\pi-3)\times 2^{8n}\right\rfloor
]

This integer represents the first (8n) binary digits of the fractional part of π.

In other words, it contains exactly the information required to reconstruct the first (n) bytes.

### Converting the Fraction into Bytes

Once the integer (N) has been calculated, we convert it into a byte sequence.
Each byte represents 8 consecutive binary digits.
For example:

[
N = 01000001\ 01000010
]

Would produce two bytes:

AB (hexadecimal)

The Python implementation uses:
```py
return lower.to_bytes(num_bytes, "big")
```

The "big" argument specifies big-endian byte ordering, meaning the most significant byte appears first.

This preserves the natural order of the fractional expansion.
